"""Rebuild E03 from manually transcribed public tables; no network required."""
from pathlib import Path
from decimal import Decimal
import csv, json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
data={k:[] for k in ("sector","trade","enterprise","projects","awards","sources")}
def source(id,country,publisher,title,url,locator="",kind="Primary publication"):
    data["sources"].append(dict(id=id,country=country,publisher=publisher,title=title,url=url,locator=locator,kind=kind,checked="2026-12-21"))
    return id
def sector(c,s,scope,vintage,period,status,label,raw,unit,note=""):
    if raw is None:return
    factors={"dollars":Decimal("0.000001"),"thousand":Decimal(".001"),"million":Decimal(1),"billion":Decimal(1000)}
    data["sector"].append(dict(country=c,source=s,scope=scope,vintage=vintage,period=period,status=status,sector=label,raw=raw,raw_unit=unit,currency={"TTO":"TTD","GUY":"GYD","JAM":"JMD","BRB":"BBD"}[c],amount_million=float(Decimal(str(raw))*factors[unit]),note=note))
s=source("TT26S","TTO","Ministry of Finance","Budget Statement 2026","https://www.finance.gov.tt/wp-content/uploads/2025/10/Budget-Statement-2026-for-web.pdf#page=29","Sector allocations")
for label,v in {"Education and training":8.766,"Health":8.214,"National security":6.366,"Public utilities":3.395,"Infrastructure":1.943,"Rural and local government":1.807,"Transport":1.840,"Agriculture":1.130,"Housing":.662}.items():
    sector("TTO",s,"Policy allocations","FY2026 budget","2026","Budget statement allocation",label,v,"billion","Selected allocations; not ministry recurrent head totals.")
s=source("TT26H","TTO","Ministry of Finance","Estimates of Recurrent Expenditure 2026","https://www.finance.gov.tt/wp-content/uploads/2026/03/Estimates-of-Recurrent-Expenditure-2026.pdf#page=22","Summary of heads")
for label,values in [
("26 Education",[5970288007,5278586000,5515203900,5080280354]),("28 Health",[5823113743,6348363000,6845578000,6752559291]),("39 Public utilities",[3115143639,2951432000,3429233055,3173919074]),("40 Energy",[645371239,677023900,633235200,548010800]),("61 Housing",[938162974,661842000,684448000,588644000]),("64 Police",[2645314216,2508277200,2623406850,2508272000]),("77 Agriculture",[652171719,652170800,640545000,722456900]),("15 Tobago House of Assembly",[2344475069,2375755600,2408495740,2742074800]),("31 Public administration / AI",[526111060,579495390,760829050,1455413513]),("78 Social development",[5563485199,5671177700,6603735150,5988335208]),("42 Rural / local government",[2268691793,2316297700,2345146200,1794797516]),("43 Works and transport",[2131574422,2642797000,2684439000,None]),("69 Works and infrastructure",[None,None,None,2057452000]),("34 Transport and civil aviation",[None,None,None,487939000]),("72 Tertiary education and skills",[None,None,None,1510274900])]:
    for (p,stage),v in zip([("2024","Actual"),("2025","Estimate"),("2025","Revised estimate"),("2026","Estimate")],values):
        sector("TTO",s,"Recurrent expenditure by head","2026 estimates",p,stage,label,v,"dollars","Head labels abbreviated; machinery-of-government changes can break comparability.")
s=source("GY26","GUY","Ministry of Finance","Budget at a Glance 2026","https://finance.gov.gy/wp-content/uploads/2026/01/Budget_at_a_Glance_2026.pdf","Sector and programme budget highlights")
for label,v in {"Education":183.6,"Health":161.1,"Housing":159.1,"Water":21.6,"Agriculture":113.2,"Energy strategy":119.4,"Roads and bridges":196.1}.items():
    sector("GUY",s,"Policy allocations","2026 budget","2026","Budget allocation",label,v,"billion","Selected sector highlights; not a full budget.")
for label,v in {"School construction":24.3,"Textbooks":2.3,"School grants":3.1,"School meals":7,"University of Guyana":14.5,"Scholarships":5.8,"Technical and vocational education":2.5,"Hospitals":24,"Health facilities":12.6,"Drugs and medical supplies":34.9,"Hinterland water":1.5,"Treated water":8.2,"Roads and drains":40.2,"Hinterland roads":10,"Energy network":66.2,"Renewables":6,"Gas-to-energy":10.7}.items():
    sector("GUY",s,"Selected programme allocations","2026 budget","2026","Budget allocation",label,v,"billion","Programme items may overlap with one another or sector totals; never aggregate.")
for label,v in [("Digital school",176.1),("Electronic health records",764)]:
    sector("GUY",s,"Selected programme allocations","2026 budget","2026","Budget allocation",label,v,"million","Programme items may overlap with sector totals.")
for sid,vintage,url,periods,values in [
("BB26","2026/27 estimates","https://www.barbadosparliament.com/uploads/document/b881569dfa85732e58678c1fbc78b194.pdf#page=28",["2024/25","2025/26","2025/26","2026/27"],[
[2787732417,1887420852,2871610610,2954247558],[86451661,88665044,89985688,161855714],[317437151,327283520,342686937,399849540],[456561083,471213166,451309098,484363047],[123771668,101698841,91466382,167172571],[211898926,175630799,135146047,428561106],[345478238,325016929,355308374,466700980],[130961186,117249042,123160518,119328657],[661865452,672027695,719017779,787290599],[174021964,92432386,83456409,169215079]]),
("BB25","2025/26 estimates","https://www.barbadosparliament.com/uploads/document/c6e7e6eb2f4cfc93fbabd690ce51d83f.pdf#page=26",["2023/24","2024/25","2024/25","2025/26"],[
[3102607310,1326731153,2589157745,2247013185],[93907605,85309598,88011444,130752720],[380358373,286245175,308991900,349427949],[774434359,553005183,413966692,443157034],[74261965,94071059,78064714,97360024],[207463669,233837179,162817515,279579194],[324020733,336433432,320059715,357478574],[120809838,124096684,113906503,126622934],[584762165,644348912,663374395,719967220],[415534430,794205679,447159566,363165239]])]:
    s=source(sid,"BRB","Parliament of Barbados",vintage+" – functional classification",url,"Table 5")
    for label,vals in zip(["General public services","Defence","Public order and safety","Economic affairs","Environment","Housing and community amenities","Health","Recreation, culture and religion","Education","Social protection"],values):
        for p,stage,v in zip(periods,["Actual","Approved","Revised estimate","Estimate"],vals):
            sector("BRB",s,"Functional classification",vintage,p,stage,label,v,"dollars","Source vintages not spliced; printed change columns/totals require reconciliation.")
s=source("JM25R","JAM","Ministry of Finance and the Public Service","Public Sector Consolidated Estimates of Expenditure 2025/26","https://www.mof.gov.jm/wp-content/uploads/Public-Sector-Consolidated-Estimates-of-Expenditure-2025-26.pdf#page=6","Recurrent net provisions")
for label,v in {"Education and departments":183528919,"Health and departments":155642960,"Agriculture, fisheries and mining":16908661,"Industry, investment and commerce":7509395,"Culture, gender and entertainment (46000)":6760502,"Science, energy and telecoms (69000)":29981471,"Local government and community (72000)":23891226}.items():
    sector("JAM",s,"Recurrent net provisions","2025/26 as presented","2025/26","As presented estimate",label,v,"thousand","Selected consolidated ministry heads; not approved or actual.")
for sid,p,url,labels,vals in [
("JM25C","2025/26","https://www.mof.gov.jm/wp-content/uploads/Public-Sector-Consolidated-Estimates-of-Expenditure-2025-26.pdf#page=7",["Office of the Prime Minister","Economic growth and job creation","Finance","National security","Justice","Labour and social security","Education (41000)","Health (42000)","Agriculture","Science, energy and telecoms"],[4574003,30552096,2643535,1836580,195681,135000,4243236,10182696,3720116,4512617]),
("JM26C","2026/27","https://www.mof.gov.jm/wp-content/uploads/2026-2027-Public-Sector-Consolidated-Estimates-of-Expenditure.pdf#page=6",["Office of the Prime Minister","Economic growth and infrastructure","Finance","Water, environment and climate","National security and peace","Justice","Labour","Education","Health","Agriculture","Energy, transport and telecoms"],[4287419,21885706,37902996,11223000,2670775,164000,300932,3407760,13825370,3130402,942000])]:
    s=source(sid,"JAM","Ministry of Finance and the Public Service","Public Sector Consolidated Estimates "+p,url,"Capital net provisions")
    for label,v in zip(labels,vals):sector("JAM",s,"Capital net provisions",p+" as presented",p,"As presented estimate",label,v,"thousand","Selected consolidated ministry heads; machinery-of-government changes; not approved or actual.")
# WITS reported 2023 merchandise trade. Values are reported USD million except HS6 product rows (USD thousand).
trades={
"TTO":([7864,9160],[("United States",2690,34.21),("China",382,4.86),("Guyana",375,4.77),("Belgium",356,4.52),("Morocco",321,4.09)],[("United States",3990,43.56),("China",720,7.86),("Italy",400,4.36),("Brazil",391,4.27),("Japan",243,2.65)],[("Methanol",1545105.09),("Ammonia",1489395.63),("Crude petroleum",1149385.61),("Liquefied natural gas",608777.09),("Direct-reduced iron",588654.52)],[("Refined petroleum",3313748.69),("Agglomerated iron ores",381060.73),("Passenger cars (specified category)",231458.69),("Other medicaments",121333.30),("Diesel trucks (specified category)",101512.22)],[[1388,745,17.65,8.14],[4172,1038,53.06,11.34],[2040,5633,25.94,61.50],[214,1739,2.72,18.98]]),
"JAM":([2002,7592],[("United States",1011,50.51),("Russian Federation",138,6.90),("Latvia",131,6.55),("Iceland",95,4.74),("United Kingdom",69,3.44)],[("United States",3135,41.29),("China",608,8),("Brazil",365,4.80),("Japan",291,3.83),("Colombia",283,3.73)],[("Refined petroleum",625645.32),("Aluminium oxide",472552.62),("Liquefied natural gas",239681.25),("Other prepared fruit",69469.01),("Aluminium ores",68007.42)],[("Refined petroleum",1076874.21),("Crude petroleum",486447.49),("Liquefied natural gas",406324.66),("Medicaments",164960.56),("Passenger cars (specified category)",155025.24)],[[172,966,8.59,12.73],[525,1055,26.24,13.90],[1283,4395,64.10,57.89],[19,1175,.94,15.48]]),
"GUY":([10812,5230],[("Trinidad and Tobago",1904,17.61),("United States",1785,16.51),("Singapore",1640,15.17),("Netherlands",1003,9.28),("United Kingdom",832,7.69)],[("United States",1581,30.23),("China",645,12.33),("Trinidad and Tobago",625,11.96),("Bahamas",236,4.51),("United Kingdom",224,4.28)],[("Crude petroleum",7170113.16),("Shipping containers",1258838.15),("Nonmonetary unwrought gold",581013.97),("Cruise or excursion boats",230035.72),("Drilling parts",229326.86)],[("Refined petroleum",984720.21),("Cargo vessels",267240.12),("Drilling parts",160206.4),("Passenger cars (specified category)",110863.26),("Rubber gaskets and seals",107879.91)],[[7384,185,68.30,3.55],[938,822,8.68,15.72],[303,2347,2.80,44.87],[2182,1876,20.18,35.87]]),
"BRB":([476,2143],[("Unspecified",150,31.56),("United States",88,18.50),("Jamaica",34,7.22),("Trinidad and Tobago",34,7.13),("Guyana",26,5.51)],[("United States",814,37.98),("Trinidad and Tobago",461,21.50),("Netherlands",140,6.54),("United Kingdom",104,4.84),("China",76,3.54)],[("Refined petroleum",165016.14),("Rum",46594.17),("Medicaments",24615.64),("Margarine",14151.18),("Biscuits, waffles and wafers",13893.75)],[("Refined petroleum",513200.85),("Other automobiles",57881.92),("Medicaments",37837.29),("Other prepared foods",26979.89),("Soybeans",15468.15)],[[31,172,6.59,8.02],[48,211,10.01,9.87],[369,1359,77.55,63.44],[25,387,5.36,18.05]])}
for c,(tot,ep,ip,eg,ig,st) in trades.items():
    s=source("WITS_"+c,c,"World Bank WITS / UN Comtrade","2023 merchandise trade summary",f"https://wits.worldbank.org/CountryProfile/en/Country/{c}/Year/2023/Summarytext","Trade totals, partners, products and stages","Reported trade")
    def trade(flow,kind,label,v,unit,share=None,rank=None):
        data["trade"].append(dict(country=c,source=s,year=2023,flow=flow,category=kind,item=label,raw=v,raw_unit=unit,usd_million=v/1000 if unit=="USD thousand" else v,share_pct=share,rank=rank))
    for i,flow in enumerate(["Exports (FOB)","Imports (CIF)"]):
        trade(flow,"Total","All reported merchandise",tot[i],"USD million")
        for rank,(label,v,share) in enumerate([ep,ip][i],1):trade(flow,"Top partners",label,v,"USD million",share,rank)
        for rank,(label,v) in enumerate([eg,ig][i],1):trade(flow,"Top HS6 products (abbreviated)",label,v,"USD thousand",None,rank)
        for label,values in zip(["Raw materials","Intermediate goods","Consumer goods","Capital goods"],st):trade(flow,"Processing stage",label,values[i],"USD million",values[i+2])
# Survey indicators: absent cells remain null rather than zero.
for c,year,n,field,vals in [
("JAM",2024,215,"Jun 2023–Mar 2025",[6.2,13.4,45,62.1,18,73.8]),
("BRB",2023,153,"Jun–Nov 2023",[5.5,None,90,104.6,None,88.7]),
("GUY",2010,165,"Mar–Jul 2011",[11.5,22.4,30,65.4,15,None])]:
    name={"JAM":"jamaica","BRB":"barbados","GUY":"guyana"}[c]
    s=source("ES_"+c,c,"World Bank Enterprise Surveys",f"Enterprise Survey {year}",f"https://www.enterprisesurveys.org/en/data/exploreeconomies/{year}/{name}","Business environment indicators","Survey")
    for (metric,unit),v in zip([("Senior management time on regulations","%"),("Operating licence","days"),("Construction permit (median)","days"),("Construction permit (mean)","days"),("Import licence","days"),("Payment under government contract","days")],vals):
        data["enterprise"].append(dict(country=c,source=s,survey_year=year,fieldwork=field,sample=n,indicator=metric,unit=unit,value=v,note="Historical survey; not current market conditions." if c=="GUY" else "Survey-weighted indicators; not a firm census."))
source("ES_GUY_PROFILE","GUY","World Bank Enterprise Surveys","Guyana 2010 country profile","https://www.enterprisesurveys.org/content/dam/enterprisesurveys/documents/country-profiles/Guyana-2010.pdf#page=13","Summary of Enterprise Survey Indicators","Survey")
source("ES_METHOD","REG","World Bank Enterprise Surveys","Methodology","https://www.enterprisesurveys.org/en/methodology","","Methods")
# IDB original approved financing, no claims about disbursement or active tender.
for c,id,sector_name,title,approved,amount,kind in [
("TTO","TT-L1071","Water","Water programme phase II","2026-12-08",235000000,"Loan"),
("TTO","TT-L1055","Water","Water programme phase I","2022-12-14",80000000,"Loan"),
("TTO","TT-L1061","Digital government","Digital transformation","2023-12-13",42000000,"Loan"),
("GUY","GY-L1087","Water","Climate-resilient water","2025-07-16",15570000,"Loan"),
("GUY","GY-T1204","Health technology","Medical aid drone demonstration","2024-11-07",450000,"Technical cooperation"),
("GUY","GY-T1210","Health technology","Health infrastructure and digital health","2026-09-04",250000,"Technical cooperation"),
("JAM","JA-L1094","Public sector","Public sector transformation","2025-11-19",70000000,"Loan"),
("JAM","JA-T1235","Enterprise","SME competitiveness","2025-08-15",150000,"Technical cooperation"),
("JAM","JA-T1222","Climate and fiscal policy","Fiscal and climate policy","2024-10-02",1000000,"Technical cooperation"),
("BRB","BA-L1063","Water","Water reclamation","2024-07-26",40000000,"Loan"),
("BRB","BA-L1065","Water","Water reclamation","2025-02-13",30000000,"Loan"),
("BRB","BA-G1008","Water","Water reclamation related grant","2025-02-13",40000000,"Investment grant"),
("BRB","BA-L1069","Water","Mains replacement and non-revenue water reduction","2025-12-03",80000000,"Loan"),
("REG","RG-T4623","Energy","Regional energy resilience","2025-02-06",875000,"Technical cooperation"),
("REG","RG-T4716","Digital health","Regional digital health","2025-07-30",500000,"Technical cooperation")]:
    s=source(id,c,"Inter-American Development Bank",title,f"https://www.iadb.org/en/project/{id}","Project details; original amount approved","Financing project")
    data["projects"].append(dict(country=c,source=s,project_id=id,sector=sector_name,title=title,approval_date=approved,status="Implementation",financing_type=kind,currency="USD",original_approved_amount=amount,note="Original approved financing; not disbursement or tender value. Related operations may overlap; no aggregation." if c!="REG" else "Regional financing; not an allocation to any one participating country."))
# CDB historical notices: date type is reported commencement or signing, not assumed award date.
base="https://www.caribank.org/sites/default/files/publication-resources/"
for id,c,title,vendor,currency,amount,date,date_type,duration,typ,tax,note,file in [
("CDB01","GUY","Veterinary services framework","Veteffect Veterinary and Public Health","EUR",161000,"2025-05-19","Commencement","32 weeks","Consultancy","Not specified","QCBS","CONTRACT%20AWARD%20INFORMATION(CONSULTANCY_SERVICES).pdf"),
("CDB02","GUY","Water treatment plant lot 2","Sigma Engineers Ltd & Hebei Wansheng Environmental Protection Engineering Co Ltd JV","GYD",1486448800,"2024-11-13","Commencement","18 months","Works","Not specified","Government-funded, non-Bank financed; published by CDB.","CONTRACT_AWARD_INFORMATION%20(WORKS)_Sigma%20Lot%202%20_0.pdf"),
("CDB03","GUY","Water engineering and construction supervision","EXP Services Inc with C.B. Associates Inc","USD",4029725.76,"2024-12-06","Commencement","26 months","Consultancy","Includes taxes","Base USD 3,381,000 plus 648,725.76 tax.","CONTRACT_AWARD_INFORMATION%20(SERVICE)_EXP%20.pdf"),
("CDB04","GUY","Linden–Mabura Hill road","Construtora Queiroz Galvao S.A.","GYD",32501421713.85,"2022-05-20","Contract signing","","Works","Not specified","Historical signed contract.","220602%20June%2001%202022_CONTRACT_AWARD_INFORMATION%20(WORKS).pdf"),
("CDB05","BRB","Airport sustainability management plan","Integrated Sustainability","USD",119920,"2021-10-04","Commencement on/before","12 months","Consultancy","Plus applicable VAT and FX levy","Historical award.","BAR_GAIA%20Pavement%20Rehab_CS_Sustainability%20Mgmt%20Plan_CAI_AMH%2004102021.pdf#page=1"),
("CDB06","REG","UWI campuses condition survey","Stantec Consulting Caribbean Limited","USD",130000,"2019-09-09","Commencement","5 months","Consultancy","Not specified","Mona, St Augustine and Cave Hill; no country split.","CDB%20Award%20-%20Consultants_GA196_REG.pdf#page=1"),
("CDB07","REG","Regional tourism HR and skills audit","A-Z Information Jamaica Ltd","USD",99850,"2021-03-18","Commencement","10 months","Consultancy","Not specified","Final award amount, not submitted offer.","Contract-Award-Information-Template_Consultancy-Services_Updated-18%20March.pdf#page=1"),
("CDB08","REG","Regional tourism multi-hazard contingency manual","University of Technology Jamaica","USD",40300,"2018-03-19","Commencement","62 professional days over 5.5 months","Consultancy","Not specified","Historical award.","Contract%20Award%20GA177%20REG%20-%20UTECH.pdf#page=1")]:
    s=source(id,c,"Caribbean Development Bank",title,base+file,"Contract award notice","Award notice")
    data["awards"].append(dict(country=c,source=s,title=title,contractor=vendor,currency=currency,amount=amount,date=date,date_type=date_type,duration=duration,contract_type=typ,tax_basis=tax,note=note))
with (HERE.parent/"data/source_registry.csv").open(encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["domain"]=="Procurement":
            source(r["id"],r["country"],r["publisher"],r["title"],r["url"],"Discovery only; no open solicitations ingested","Portal only")
summary={k:len(v) for k,v in data.items()}
summary["countries"]=["TTO","GUY","JAM","BRB"]
summary["as_of"]="2026-12-21"
for k,rows in data.items():
    with (HERE/"data"/(k+".csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(HERE/"data/summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
data["summary"]=summary
html=(HERE/"dashboard_template.html").read_text(encoding="utf-8")
(ROOT/"docs/sector-commercial/index.html").write_text(html.replace("__E03_PAYLOAD__",json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")),encoding="utf-8")
print(summary)
