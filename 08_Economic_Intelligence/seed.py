"""Create the frozen E01 source registry and curated numerical pilot."""
from pathlib import Path
import csv,json
P=Path(__file__).resolve().parent
D=P/'data'
D.mkdir(exist_ok=True)
DATE='2026-12-21'
countries=[
('TTO','Trinidad and Tobago','CARICOM','en'),('JAM','Jamaica','CARICOM','en'),('GUY','Guyana','CARICOM','en'),('BRB','Barbados','CARICOM','en'),
('ATG','Antigua and Barbuda','CARICOM','en'),('BHS','The Bahamas','CARICOM','en'),('BLZ','Belize','CARICOM','en'),('DMA','Dominica','CARICOM','en'),('GRD','Grenada','CARICOM','en'),('HTI','Haiti','CARICOM','fr'),('MSR','Montserrat','CARICOM','en'),('KNA','Saint Kitts and Nevis','CARICOM','en'),('LCA','Saint Lucia','CARICOM','en'),('VCT','Saint Vincent and the Grenadines','CARICOM','en'),('SUR','Suriname','CARICOM','nl'),
('AIA','Anguilla','Other Caribbean jurisdictions','en'),('VGB','British Virgin Islands','Other Caribbean jurisdictions','en'),('CYM','Cayman Islands','Other Caribbean jurisdictions','en'),('TCA','Turks and Caicos Islands','Other Caribbean jurisdictions','en'),('BMU','Bermuda','Other Caribbean jurisdictions','en'),
('DOM','Dominican Republic','Other Caribbean jurisdictions','es'),('PRI','Puerto Rico','Other Caribbean jurisdictions','es'),('ABW','Aruba','Other Caribbean jurisdictions','nl'),('CUW','Curaçao','Other Caribbean jurisdictions','nl'),('SXM','Sint Maarten','Other Caribbean jurisdictions','en'),('MTQ','Martinique','Other Caribbean jurisdictions','fr'),('GLP','Guadeloupe','Other Caribbean jurisdictions','fr'),('GUF','French Guiana','Other Caribbean jurisdictions','fr'),('BES-BON','Bonaire','Other Caribbean jurisdictions','nl'),('BES-SAB','Saba','Other Caribbean jurisdictions','nl'),('BES-EUX','Sint Eustatius','Other Caribbean jurisdictions','nl'),('VIR','US Virgin Islands','Other Caribbean jurisdictions','en'),('CUB','Cuba','Other Caribbean jurisdictions','es'),('MAF','Saint Martin','Other Caribbean jurisdictions','fr'),('BLM','Saint Barthélemy','Other Caribbean jurisdictions','fr')]
C=[dict(id=i,name=n,scope=g,language=l,priority='Pilot' if i in ('TTO','JAM','GUY','BRB') else 'Expansion',wdi_code=i if i in ('TTO','JAM','GUY','BRB','ATG','BHS','BLZ','DMA','GRD','HTI','KNA','LCA','VCT','SUR','VGB','CYM','TCA','BMU','DOM','PRI','ABW','CUW','SXM','VIR','CUB','MAF') else None) for i,n,g,l in countries]
S=[]
def source(id,country,domain,title,publisher,url,kind='portal',language='en',cadence='By publisher release',notes='',access='Public link; check dataset-specific reuse terms',status='located',verified=DATE):
 S.append(dict(id=id,country=country,domain=domain,title=title,publisher=publisher,url=url,kind=kind,language=language,frequency=cadence,access=access,status=status,verified_on=verified,notes=notes))
source('WB_API','REG','Macro','World Bank Indicators API','World Bank','https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures','API documentation',notes='Connector implemented; live ingestion not verified in this environment.')
source('IMF_WEO','REG','Macro','World Economic Outlook','IMF','https://data.imf.org/datasets/WEO','dataset',cadence='Twice annually',notes='Keep historical data, staff estimates and forecasts separate.')
source('IMF_FM','REG','Fiscal','Fiscal Monitor','IMF','https://data.imf.org/Datasets/FM','dataset',cadence='Twice annually',notes='Fiscal Monitor estimates may differ from national/GFS series.')
source('CARICOM_DATA','REG','Macro','CARICOM available datasets','CARICOM','https://statistics.caricom.org/available-datasets/','dataset catalogue')
source('CARICOM_NSO','REG','Household','National statistical offices directory','CARICOM','https://statistics.caricom.org/national-stats-offices/')
source('CARICOM_CB','REG','Monetary','National central banks directory','CARICOM','https://statistics.caricom.org/national-central-banks/')
source('CDB','REG','Development','CDB Knowledge Hub','Caribbean Development Bank','https://www.caribank.org/knowledge-hub')
source('ECLAC','REG','Macro','CEPALSTAT','ECLAC','https://statistics.cepal.org/portal/cepalstat/?lang=en','data portal',language='en/es')
source('IDB','REG','Development','IDB Open Data','Inter-American Development Bank','https://data.iadb.org/','data portal',language='en/es')
source('ECCB','REG','Monetary','ECCB statistical dissemination (UN directory reference)','UN Statistics Division','https://millenniumindicators.un.org/wiki/pages/viewpage.action?pageId=87430422','directory',notes='National and ECCU data; current direct download endpoints still to verify.')
source('PIP','REG','Household','Poverty and Inequality Platform','World Bank','https://pip.worldbank.org/about','data portal')
source('ILO','REG','Household','ILOSTAT data tools','ILO','https://ilostat.ilo.org/data/','data portal')
source('COMPETE','REG','Commercial','PROTEqIN and IFPG enterprise datasets','Compete Caribbean','https://www.competecaribbean.org/proteqin-ifpg-datasets/','survey archive',notes='Separate survey waves and weights; access and rights review before ingestion.')
source('EXPORT','REG','Commercial','Caribbean Export','Caribbean Export Development Agency','https://carib-export.com/en')
source('COMTRADE','REG','Trade','UN Comtrade','United Nations Statistics Division','https://comtrade.un.org/en','data portal',notes='Observe access limits and use policy.')
source('FAO','REG','Sector','FAOSTAT','FAO','https://www.fao.org/faostat/en/','data portal')
source('OCDS','REG','Procurement','Open Contracting Data Registry','Open Contracting Partnership','https://data.open-contracting.org/en/','data portal',notes='Coverage varies by publisher; not every Caribbean jurisdiction participates.')
source('PROCURETT','TTO','Procurement','ProcureTT','Office of Procurement Regulation','https://procurett.oprtt.org/')
source('GOJEP','JAM','Procurement','Procurement e-services / GOJEP','Office of Public Procurement Policy','https://procureja.gov.jm/e-services-2/')
source('TTSE','TTO','Commercial','Listed securities','Trinidad and Tobago Stock Exchange','https://www.stockex.co.tt/listed-securities/')
# Country publication entry points. One-off reports are not represented as archives.
budgets=[
('TTO','National budget archive','Ministry of Finance','https://www.finance.gov.tt/publications/national-budget/','archive'),
('JAM','Budget documents','Ministry of Finance and Public Service','https://www.mof.gov.jm/documents/budgets/','archive'),
('GUY','Budget estimates','Ministry of Finance','https://finance.gov.gy/budget/budget-estimates/','archive'),
('BRB','2026–27 expenditure and revenue estimates announcement','Government Information Service','https://gisbarbados.gov.bb/blog/estimates-of-expenditure-revenue-for-2026-2027/','single vintage'),
('ATG','2027 budget statement','Government of Antigua and Barbuda','https://ab.gov.ag/pdf/budget/2027/2027_budget_statement.pdf','single vintage'),
('BHS','Annual budget portal','Government of The Bahamas','https://www.bahamasbudget.gov.bs/','archive'),
('BLZ','Approved estimates 2026–27','Ministry of Finance','https://mof.gov.bz/ova_doc/approved-estimates-of-revenue-and-expenditure-2026-2027/','single vintage'),
('DMA','Budget addresses','Ministry of Finance','https://www.finance.gov.dm/en/publications/budget-addresses','archive'),
('GRD','Annual estimates','Government of Grenada','https://grenadagov.openbook.questica.com/','archive'),
('HTI','Lois de finances et budget','Ministère de l’Économie et des Finances','https://www.mef.gouv.ht/budgets/lois','archive'),
('MSR','2026–27 budget announcement','Government of Montserrat','https://www.gov.ms/2026/04/21/montserrats-premier-presents-xcd345-95-million-dollar-budget/','single vintage'),
('KNA','2026 estimates, volume 2','Ministry of Finance','https://mof.gov.kn/wp-content/uploads/2026/01/2026-ESTIMATES-WEBSITE-VOL-2.pdf','single vintage'),
('LCA','Office of the Budget','Department of Finance','https://finance.gov.lc/departments/view/52','agency entry point'),
('VCT','Ministry of Finance publication entry point','Ministry of Finance','https://www.finance.gov.vc/finance/','agency entry point'),
('SUR','Financieel Jaarplan 2026','Government of Suriname','https://gov.sr/wp-content/uploads/2025/10/Financieel-JaarPlan-2026.pdf','single vintage'),
('AIA','Appropriation Act / 2026 estimates','Government of Anguilla','https://gov.ai/storage/documents/2026-03-18-011937_1898942126.pdf','single vintage'),
('VGB','Budget address 2026','Government of the Virgin Islands','https://bvi.org.uk/wp-content/uploads/2025/11/2026_budget_address_vf.pdf','single vintage'),
('CYM','Plan and Estimates 2026–27','Cayman Islands Government','https://cigarchives.gov.ky/publication-detail/plan-and-estimates-2026-27','single vintage'),
('TCA','Approved estimates 2026–27','Ministry of Finance','https://gov.tc/mof/wp-content/uploads/2026/05/Approved-Turks-and-Caicos-Islands-26-27-Estimates-1.pdf','single vintage'),
('BMU','Budget statements','Government of Bermuda','https://www.gov.bm/budget','archive'),
('DOM','Datos abiertos (including budget execution)','DIGEPRES','https://digepres.gob.do/transparencia/datos-abiertos/','archive'),
('PRI','Certified FY2027 budget notice','Fiscal Oversight and Management Board','https://oversightboard.pr.gov/oversight-board-certifies-fiscal-year-2027-commonwealth-budget/','single vintage'),
('ABW','Budget process','Government of Aruba','https://www.finance.gov.aw/nl/begrotingscyclus','agency entry point'),
('SXM','2026 draft budget notice','Government of Sint Maarten','https://www.sintmaartengov.org/news/Pages/press-release.aspx?slug=budget-2026-submitted-to-parliament-government-commits-to-higher-standards-greater-accountability-and-timely-delivery','single vintage'),
('VIR','FY2027 executive budget','Office of Management and Budget','https://omb.vi.gov/wp-content/uploads/2026/06/FY2027-Updated-Executive-Budget.pdf','single vintage')]
lang={i:l for i,n,g,l in countries}
for c,t,p,u,k in budgets:
 source('BUD_'+c,c,'Fiscal',t,p,u,k,lang[c],'Fiscal-year publication', 'Permanent historical archive and series extraction not assessed.' if k!='archive' else 'Document vintages and financial classification need verification.')
for c in ['MTQ','GLP','GUF','MAF','BLM']:
 source('CEROM_'+c,c,'Macro','CEROM overseas economic accounts','IEDOM','https://www.iedom.fr/CEROM','programme entry point','fr',notes='Territory-specific fiscal archives still to locate; verify individual coverage.')
for c in ['BES-BON','BES-SAB','BES-EUX']:
 source('CBS_'+c,c,'Macro','Caribbean Netherlands GDP','Statistics Netherlands','https://www.cbs.nl/en-gb/figures/detail/84789ENG?q=gdp','statistical table','en/nl',notes='2024 display; separate island statistics; fiscal accounts still to locate.')
# Reuse only explicitly identified national office links from the earlier R13 source registry.
prior=json.loads((P.parent/'07_Caribbean_Evidence/R13/data/sources.json').read_text(encoding='utf-8'))
for x in prior:
 if x['id'].endswith('-NSO') and x['country'] in lang:
  source('R13_'+x['id'],x['country'],'Household',x['title'],x['publisher'],x['url'],'national office / census',lang[x['country']],notes='Inherited R13 entry; no fresh individual-page check in E01.',status='inherited',verified=x.get('verified_on',''))
# Source-specific numerical records. Rounded figures displayed by WDI; no actual/estimate assumption.
macro_sources=[
('WDI_GROWTH','NY.GDP.MKTP.KD.ZG','Real GDP growth','%','https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG?locations=A9-ZJ&most_recent_value_desc=false','Historical provider series; may include staff estimates.'),
('WDI_CPI','FP.CPI.TOTL.ZG','Consumer price inflation','%','https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG?locations=ZJ','IMF IFS via WDI; historical observations may be revised.'),
('WDI_UNEMP','SL.UEM.TOTL.ZS','Unemployment (modelled ILO estimate)','% of labour force','https://data.worldbank.org/indicator/SL.UEM.TOTL.ZS?locations=ZJ-GY','Modelled ILO estimates, not necessarily national survey rates.'),
('WDI_PCAP','NY.GDP.PCAP.CD','GDP per capita (current US dollars)','USD/person','https://data.worldbank.org/indicator/NY.GDP.PCAP.CD?locations=GY-S3','Nominal, not purchasing-power adjusted.'),
('WDI_MERCH','TG.VAL.TOTL.GD.ZS','Merchandise trade','% of GDP','https://data.worldbank.org/indicator/TG.VAL.TOTL.GD.ZS?locations=ZJ','Goods only; not total goods and services trade.')]
M=[]
for id,code,title,unit,url,note in macro_sources:
 source(id,'REG','Macro',title,'World Bank WDI',url,'indicator table',cadence='Annual',notes=note+' Rounded display values transcribed; no API fetch claimed.',access='WDI indicator page: CC BY 4.0',status='extracted')
source('WDI_PCAP_JAM','JAM','Macro','GDP per capita (current US dollars)','World Bank WDI','https://data.worldbank.org/indicator/NY.GDP.PCAP.CD?locations=JM','indicator table',cadence='Annual',access='WDI indicator page: CC BY 4.0',status='extracted',notes='Rounded display value; no API fetch claimed.')
lookup={id:(code,title,unit,note) for id,code,title,unit,url,note in macro_sources}
def add_macro(id,rows):
 code,title,unit,note=lookup[id]
 for c,y,v in rows:
  s='WDI_PCAP_JAM' if id=='WDI_PCAP' and c=='JAM' else id
  M.append(dict(country=c,indicator=code,label=title,year=y,value=v,unit=unit,status='modelled estimate' if id=='WDI_UNEMP' else 'published historical series (may include estimates)',source_id=s,acquired_on=DATE,precision='rounded display value',note=note))
def y25(d): return [(c,2025,v) for c,v in d.items()]
add_macro('WDI_GROWTH',y25(dict(HTI=-2.7,TTO=-0.8,LCA=-0.6,JAM=0.1,PRI=0.3,SUR=1.8,DOM=2.1,KNA=2.7,BRB=2.7,BLZ=2.7,DMA=3.1,VCT=3.4,SXM=3.4,GRD=4.4,ATG=5.0,GUY=19.3))+ [('CUB',2024,-1.1),('BHS',2024,3.4),('CYM',2024,3.8),('CUW',2024,5.0),('TCA',2024,5.6),('ABW',2024,6.8)])
add_macro('WDI_CPI',y25(dict(ATG=1.4,BHS=1.1,BRB=.8,BLZ=1.1,DMA=2.5,DOM=3.9,GRD=.6,GUY=3.3,HTI=28.6,JAM=4.0,LCA=2.0,VCT=.8,SUR=9.2,TTO=1.0))+ [('ABW',2019,4.3),('CYM',2016,-.6),('CUW',2019,2.6),('SXM',2017,2.2),('KNA',2023,3.6)])
add_macro('WDI_UNEMP',y25(dict(BHS=9.2,BRB=6.5,BLZ=8.9,CUB=1.7,DOM=5.1,GUY=12.0,HTI=14.9,JAM=3.3,PRI=6.0,LCA=9.5,VCT=18.0,SUR=7.8,TTO=3.3,VIR=11.4,BMU=3.2)))
add_macro('WDI_PCAP',y25(dict(ATG=24819.2,BRB=28364.8,BLZ=7865.5,DMA=10989.0,GRD=12106.9,GUY=32413.8,KNA=25223.0,LCA=14745.8,VCT=12561.8,SUR=7069.9,TTO=18967.3,JAM=8002.9))+[('BHS',2024,39455.4)])
add_macro('WDI_MERCH',y25(dict(ATG=41.5,BRB=33.1,BLZ=56.4,DMA=39.1,DOM=35.6,GRD=48.4,GUY=106.7,HTI=16.2,JAM=41.3,SXM=80.7,KNA=37.5,LCA=41.2,VCT=43.5,SUR=108.1,TTO=48.6))+[('ABW',2024,39.7),('BHS',2024,35.6),('CYM',2024,26.4),('CUB',2020,8.3),('CUW',2024,71.5),('MAF',2021,145.6),('TCA',2024,26.2)])
# BMU unemployment was shown on a different all-country table. Preserve exact locator.
source('WDI_UNEMP_BMU','BMU','Macro','Unemployment, total (modelled ILO estimate)','World Bank WDI','https://data.worldbank.org/indicator/SL.UEM.TOTL.ZS','indicator table',cadence='Annual',access='WDI indicator page: CC BY 4.0',status='extracted')
for r in M:
 if r['country']=='BMU' and r['source_id']=='WDI_UNEMP':r['source_id']='WDI_UNEMP_BMU'
# Fiscal records; the measure and scope are not harmonised across countries.
F=[]
def fiscal(c,period,stage,measure,value,currency,scale,scope,source_id,locator,note=''):
 F.append(dict(country=c,period=period,stage=stage,measure=measure,value=value,currency=currency,scale=scale,scope=scope,source_id=source_id,locator=locator,note=note,acquired_on=DATE))
source('TTO_FY26','TTO','Fiscal','FY2026 budget statement','Ministry of Finance','https://www.finance.gov.tt/wp-content/uploads/2025/10/Budget-Statement-2026-for-Smartphone.pdf#page=128','document',status='extracted',notes='Selected numeric facts; original estimates as presented, not actuals.')
for m,v in [('Total revenue',55.367),('Total expenditure',59.232),('Oil revenue',11.254),('Non-oil revenue',43.402),('Capital revenue',.711),('Education and training allocation',8.766),('Health allocation',8.214)]:
 fiscal('TTO','FY2026','Budget estimate',m,v,'TTD','billion','Budget statement central fiscal allocations','TTO_FY26','p.128','As presented; not actual spending.')
source('JAM_A3','JAM','Fiscal','Interim fiscal policy paper as passed — Table A3','Ministry of Finance and Public Service','https://www.mof.gov.jm/wp-content/uploads/IFPP-2026-Book-As-Passed.pdf#page=38','document',status='extracted',notes='Central government; actual, provisional, estimated and projected values labelled.')
for period,stage,rev,exp in [('2022/23','Actual',827775.1,819989.0),('2023/24','Actual',925283.0,924110.8),('2024/25','Actual',1058575.6,1050899.6),('2025/26','Provisional',1066533.2,1157280.3),('2026/27','Estimate',1069692.2,1265396.1),('2027/28','Projection',1165158.9,1330563.4),('2028/29','Projection',1239750.2,1370781.8),('2029/30','Projection',1317114.4,1425669.7)]:
 for m,v in [('Revenue and grants',rev),('Total expenditure',exp)]:
  fiscal('JAM',period,stage,m,v,'JMD','million','Central government','JAM_A3','Table A3, PDF p.38')
source('JAM_A1','JAM','Fiscal','Interim fiscal policy paper as presented — Table A1','Ministry of Finance and Public Service','https://www.mof.gov.jm/wp-content/uploads/Fiscal-Policy-Paper-FY-2026-27-Interim-Report-As-Presented-002.pdf#page=35','document',status='extracted',notes='The first supplementary estimates are proposals; not actual expenditure.')
for stage,vals in [('Originally approved',(1083532.3,1274191.1,1194450.8,79740.4,210955.7)),('Proposed supplementary',(1069692.2,1265396.1,1195655.8,69740.4,198480.2))]:
 for m,v in zip(['Revenue and grants','Total expenditure','Recurrent expenditure','Capital expenditure','Interest'],vals):fiscal('JAM','2026/27',stage,m,v,'JMD','million','Central government','JAM_A1','Table A1, PDF p.35','Distinct document vintage from Table A3.')
source('GUY_T6','GUY','Fiscal','2026 budget estimates volume 1 — Table 6','Ministry of Finance','https://finance.gov.gy/wp-content/uploads/2026/01/BudgetEstimates_2026_Volume1.pdf#page=46','document',status='extracted',notes='Current expenditure by agency only; not total sector expenditure.')
for m,vals in [('Ministry of Finance',(55188968,65878569,65768018,62723629)),('Ministry of Agriculture',(38013941,33957450,33919652,37889872)),('Ministry of Education',(43040382,57472306,58677526,68994299)),('Ministry of Health',(58250712,73385874,72942085,89603261)),('Ministry of Human Services and Social Security',(46016226,56721639,62240442,76732873)),('Ministry of Culture, Youth and Sport',(3675944,4100749,4090297,4733595))]:
 for (period,stage),v in zip([('2024','Actual'),('2025','Budget estimate'),('2025','Revised estimate'),('2026','Budget estimate')],vals):
  fiscal('GUY',period,stage,m,v,'GYD','thousand','Central government agency current expenditure','GUY_T6','Table 6, PDF p.46','Native agency classification; no capital spending.')
source('BRB_APPROVED','BRB','Fiscal','Approved estimates 2023–24','Parliament of Barbados','https://www.barbadosparliament.com/uploads/document/5c432e58d8b306100f43a73e0ed889e5.pdf#page=1','document',status='extracted',notes='Cover page aggregates; excess is not necessarily fiscal deficit.')
source('BRB_DRAFT','BRB','Fiscal','Draft estimates 2026–27','Parliament of Barbados','https://www.barbadosparliament.com/uploads/quick_link/3b58b9fdaba077adc1342055a9c7e962.pdf#page=1','document',status='extracted',notes='Cover page draft estimates; no inference of final passage.')
for period,stage,s,rev,exp in [('2023/24','Approved estimate','BRB_APPROVED',3499760311,4306180805),('2026/27','Draft estimate','BRB_DRAFT',4395536769,6138584854)]:
 for m,v in [('Current revenue',rev),('Total expenditure',exp)]:
  fiscal('BRB',period,stage,m,v,'BBD','units','Estimates cover page',s,'Cover page, PDF p.1','Expenditure less current revenue is not a harmonised deficit measure.')
# Worklist for every jurisdiction: status is evidence acquisition, not policy performance.
types=['Budget statement','Approved expenditure estimates','Revenue estimates','Supplementary budget','Actual expenditure/outturn','Public investment programme','Medium-term fiscal strategy','Debt report','Auditor General report','Procurement plans/awards','State enterprise statements','National development strategy']
W=[]
for c in C:
 for typ in types:
  known=next((x for x in S if x['id']=='BUD_'+c['id']),None)
  acquired=any(x['country']==c['id'] for x in F)
  # Seed only an entry point, not document acquisition.
  W.append(dict(country=c['id'],document_type=typ,priority=c['priority'],source_id=known['id'] if known else '',status='entry point located; specific vintages pending' if known else 'source discovery pending',target_years='2012–2026 where available',notes='Fiscal-year and stage must be confirmed per document; links are not document downloads.'))
def dump(name,rows):
 (D/name).write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def csvdump(name,rows):
 with (D/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
dump('jurisdictions.json',C);csvdump('source_registry.csv',S);csvdump('macro_snapshot.csv',M);csvdump('fiscal_snapshot.csv',F);csvdump('document_worklist.csv',W)
print(len(C),len(S),len(M),len(F),len(W))
