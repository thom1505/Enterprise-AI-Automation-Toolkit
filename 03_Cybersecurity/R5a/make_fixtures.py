"""Generate authored fictional examples. Never use these records as field evidence."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
groups={
"Govern":[("GV1","Approved cyber policy and named accountable owner","Legal","Board or programme director",4,4,"Approve scope, authority and policy; retain dated approval."),
("GV2","Risk oversight and supplier accountability","Organizational","Risk lead",5,5,"Establish a risk register and supplier review with accountable owners."),
("GV3","Legal obligations and escalation register","Legal","Legal / compliance lead",4,3,"Validate applicable obligations with authorized legal counsel.")],
"Identify":[("ID1","Inventory of critical services and data","Technical","IT operations lead",5,5,"Inventory in-scope services, data assets, owners and dependencies."),
("ID2","Risk and dependency assessment","Organizational","Risk lead",5,5,"Review service impacts and dependencies with service owners."),
("ID3","Improvement tracking","Organizational","Programme manager",3,3,"Maintain improvement records with owners, due dates and evidence.")],
"Protect":[("PR1","Access lifecycle and MFA coverage evidence","Technical","Identity administrator",5,6,"Review access and verify approved MFA coverage on in-scope accounts."),
("PR2","Role-based awareness and training","Capacity development","Training lead",3,4,"Pilot training and measure completion and knowledge checks."),
("PR3","Controlled backup and configuration practices","Technical","IT operations lead",5,6,"Document backup scope and verify controlled configuration procedures.")],
"Detect":[("DE1","Monitoring scope and alert ownership","Technical","Security operations lead",5,5,"Define monitored systems and alert ownership; test approved alerts."),
("DE2","Triage and escalation records","Technical","Security operations lead",4,4,"Exercise alert triage and confirm escalation records."),
("DE3","Information-sharing arrangements","Cooperation","Security coordinator",3,3,"Agree approved information-sharing contacts and boundaries.")],
"Respond":[("RS1","Incident roles and response plan","Organizational","Incident coordinator",5,5,"Approve response plan and exercise role assignments."),
("RS2","Internal and external communication plan","Cooperation","Communications lead",4,3,"Validate contact lists and authorized communication channels."),
("RS3","Response exercises and lessons","Capacity development","Incident coordinator",4,5,"Facilitate a tabletop exercise and track corrective actions.")],
"Recover":[("RC1","Recovery objectives and restore test evidence","Technical","Continuity lead",5,6,"Agree recovery objectives and run an authorized non-production restore test."),
("RC2","Continuity coordination and service communications","Cooperation","Continuity lead",4,4,"Confirm recovery handoffs and approved communications."),
("RC3","Post-recovery review and follow-up","Organizational","Programme manager",3,3,"Review recovery outcomes and assign corrective actions.")]}
catalog=[]
for function,items in groups.items():
    for id,title,pillar,owner,impact,days,action in items:
        catalog.append(dict(id=id,function=function,title=title,pillar=pillar,owner=owner,impact=impact,person_days=days,target=3,action=action))
scenarios=[]
for id,name,levels in [
("A","Illustrative public-service office",[2,1,None,2,1,1,1,2,1,None,1,0,2,1,0,1,None,1]),
("B","Illustrative regional nonprofit",[1,0,None,1,0,1,2,2,None,0,None,1,1,1,0,0,1,None]),
("C","Illustrative digital service provider",[3,2,2,3,2,2,3,2,3,2,2,1,3,2,2,2,2,2])]:
    rows=[]
    for ctl,level in zip(catalog,levels):
        rows.append(dict(control_id=ctl["id"],level=level,evidence_ref=None if level is None else f"FIXTURE-{id}-{ctl['id']}",evidence_note="Fictional placeholder; no supporting records supplied." if level is None else f"Authored software fixture at ordinal level {level}; no real institutional evidence."))
    scenarios.append(dict(id=id,name=name,classification="SYNTHETIC",observations=rows))
for file,data in [("catalog.json",catalog),("scenarios.json",scenarios)]:
    (ROOT/file).write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
