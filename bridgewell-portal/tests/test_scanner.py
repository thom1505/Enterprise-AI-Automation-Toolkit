import socket
import struct
import threading

import pytest
from portal.security import scan_file


@pytest.mark.parametrize("reply,clean", [(b"stream: OK\0", True), (b"stream: Eicar FOUND\0", False), (b"stream: OK", False)])
def test_clamd_stream_protocol(tmp_path, settings, reply, clean):
    path = tmp_path / "sample"
    path.write_bytes(b"sample content")
    received = bytearray()
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        from dataclasses import replace
        config = replace(settings, clam_host="127.0.0.1", clam_port=listener.getsockname()[1])

        def serve():
            conn, _ = listener.accept()
            with conn:
                def exact(n):
                    data = b""
                    while len(data) < n:
                        chunk = conn.recv(n - len(data))
                        if not chunk:
                            raise EOFError()
                        data += chunk
                    return data
                assert exact(10) == b"zINSTREAM\0"
                while True:
                    size = struct.unpack("!I", exact(4))[0]
                    if not size:
                        break
                    received.extend(exact(size))
                conn.sendall(reply)

        thread = threading.Thread(target=serve)
        thread.start()
        try:
            if clean:
                scan_file(path, config)
            else:
                with pytest.raises(ValueError):
                    scan_file(path, config)
        finally:
            thread.join(timeout=5)
        assert received == b"sample content"
