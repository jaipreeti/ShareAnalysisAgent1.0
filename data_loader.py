import pandas as pd
import yfinance as yf
import requests
from datetime import datetime, timedelta
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


# Major and Mid-Cap Indian stocks to monitor (100+ stocks)
INDIAN_STOCKS = [
    # Top 30 Nifty 50 stocks
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'ICICIBANK.NS', 'INFY.NS',
    'HINDUNILVR.NS', 'ITC.NS', 'KOTAKBANK.NS', 'LT.NS', 'AXISBANK.NS',
    'MARUTI.NS', 'BAJFINANCE.NS', 'BAJAJ-AUTO.NS', 'HCLTECH.NS', 'WIPRO.NS',
    'BHARTIARTL.NS', 'ADANIPORTS.NS', 'ADANIGREEN.NS', 'ADANITRANS.NS', 'ULTRACEMCO.NS',
    'ASIANPAINT.NS', 'NESTLEIND.NS', 'TITAN.NS', 'BAJAJFINSV.NS', 'SHREECEM.NS',
    'GRASIM.NS', 'HEROMOTOCO.NS', 'CIPLA.NS', 'DRREDDY.NS', 'SUNPHARMA.NS',
    # Additional important stocks
    'NTPC.NS', 'POWERGRID.NS', 'ONGC.NS', 'COALINDIA.NS', 'GAIL.NS',
    'JSWSTEEL.NS', 'TATASTEEL.NS', 'HINDALCO.NS', 'VEDL.NS', 'JINDALSTEL.NS',
    'SBICARD.NS', 'SBIN.NS', 'HDFC.NS', 'INDIGO.NS', 'SPICEJET.NS',
    'AIRTEL.NS', 'ADANIPOWER.NS', 'ADANIENT.NS', 'APOLLOHOSP.NS', 'BIOCON.NS',
    'DLF.NS', 'EICHERMOT.NS', 'GODREJCP.NS', 'INDUSIND.NS', 'KPITTECH.NS',
    'LTIM.NS', 'MARICO.NS', 'MPHASIS.NS', 'NMDC.NS', 'NLCINDIA.NS',
    'PAGEIND.NS', 'PERSISTENT.NS', 'PIDILITIND.NS', 'PNBHOUSING.NS', 'RBLBANK.NS',
    'SAIL.NS', 'SBILIFE.NS', 'SIEMENS.NS', 'SUZLON.NS', 'TECHM.NS',
    'TORNTPHARM.NS', 'UBL.NS', 'UNIONBANK.NS', 'UPL.NS', 'VOLTAS.NS',
    'WHIRLPOOL.NS', 'ZEEL.NS', 'ZOMATO.NS', 'AUBANK.NS', 'BANKINDIA.NS',
    'EXIDEIND.NS', 'IBREALEST.NS', 'IDBI.NS', 'IOC.NS', 'IPCALAB.NS',
    'IRB.NS', 'IRCTC.NS', 'ISEC.NS', 'ISGEC.NS', 'ISMTLTD.NS',
    'JKCEMENT.NS', 'JPPOWER.NS', 'JSL.NS', 'JUBLFOOD.NS', 'KAJARIACER.NS',
    'KALPATARU.NS', 'KALYANIFORGE.NS', 'KALYANIGROUP.NS', 'KALYANKJIL.NS', 'KANSAINER.NS',
    'KARUTURI.NS', 'KBL.NS', 'KHADOMARK.NS', 'KHAITAN.NS', 'KHARATDS.NS',
    'KIOCL.NS', 'KIRIINDUS.NS', 'KIRLOSENG.NS', 'KIRLOSGMIT.NS', 'KIRLOSKAR.NS',
    'KKC.NS', 'KKTL.NS', 'KOPRAN.NS', 'KOTAKBANK.NS', 'KPIL.NS',
    'KRBL.NS', 'KREBSLTD.NS', 'KRIDHAN.NS', 'KRISHCA.NS', 'KSKBANK.NS',
    'KSONITE.NS', 'KTSTOCK.NS', 'KULDEEPIND.NS', 'KUMARPARK.NS', 'KYMAHGEO.NS',
    'LABORTUS.NS', 'LAKESTEEL.NS', 'LALBROS.NS', 'LAMBODHARM.NS', 'LAMAUTO.NS',
    'LAXMILAC.NS', 'LBFORGE.NS', 'LCCINFRA.NS', 'LCCSCREEN.NS', 'LEEIND.NS',
    'LEMONTREE.NS', 'LETSGROW.NS', 'LGBBROSLTD.NS', 'LGIL.NS', 'LGINFRA.NS'
]

# BSE stocks (Bombay Stock Exchange) - Most actively traded
BSE_STOCKS = [
    # Top BSE Sensex stocks
    'RELIANCE.BO', 'TCS.BO', 'HDFCBANK.BO', 'ICICIBANK.BO', 'INFY.BO',
    'HINDUNILVR.BO', 'ITC.BO', 'KOTAKBANK.BO', 'LT.BO', 'AXISBANK.BO',
    'MARUTI.BO', 'BAJFINANCE.BO', 'BAJAJ-AUTO.BO', 'HCLTECH.BO', 'WIPRO.BO',
    'BHARTIARTL.BO', 'ADANIPORTS.BO', 'ASIANPAINT.BO', 'NESTLEIND.BO', 'TITAN.BO',
    'BAJAJFINSV.BO', 'SHREECEM.BO', 'GRASIM.BO', 'HEROMOTOCO.BO', 'CIPLA.BO',
    'DRREDDY.BO', 'SUNPHARMA.BO', 'NTPC.BO', 'POWERGRID.BO', 'ONGC.BO',
    # Additional BSE stocks
    'COALINDIA.BO', 'GAIL.BO', 'JSWSTEEL.BO', 'TATASTEEL.BO', 'HINDALCO.BO',
    'VEDL.BO', 'SBIN.BO', 'HDFC.BO', 'INDIGO.BO', 'DLF.BO',
    'GODREJCP.BO', 'INDUSIND.BO', 'MARICO.BO', 'NMDC.BO', 'SAIL.BO',
    'SBILIFE.BO', 'SIEMENS.BO', 'TECHM.BO', 'UBL.BO', 'UPL.BO',
    'VOLTAS.BO', 'WHIRLPOOL.BO', 'ZEEL.BO', 'BANKINDIA.BO', 'EXIDEIND.BO',
    'IDBI.BO', 'IOC.BO', 'JKCEMENT.BO', 'JSL.BO', 'KAJARIACER.BO',
    'KIOCL.BO', 'KIRLOSENG.BO', 'KPIL.BO', 'KRBL.BO', 'KSKBANK.BO',
    'LEMONTREE.BO', 'LGBBROSLTD.BO', 'LGIL.BO', 'MAHABANK.BO', 'MAHINDCIE.BO',
    'MAHLIFE.BO', 'MAHLOG.BO', 'MAHSCOOTER.BO', 'MAHSEAMLES.BO', 'MAITHANALL.BO',
    'MAJESCO.BO', 'MALUPAPER.BO', 'MANGALAM.BO', 'MANGCHEFER.BO', 'MANGTIMBER.BO',
    'MANINDS.BO', 'MANINFRA.BO', 'MANUGRAPH.BO', 'MARALOVER.BO', 'MARATHON.BO',
    'MARINE.BO', 'MARKSANS.BO', 'MARSHALL.BO', 'MARUTI.BO', 'MASTEK.BO',
    'MATRIMONY.BO', 'MAWANASUG.BO', 'MAXHEALTH.BO', 'MAXIND.BO', 'MAXVIL.BO',
    'MAYURUNIQ.BO', 'MAZDA.BO', 'MAZDOCK.BO', 'MBAPL.BO', 'MBECL.BO',
    'MBLINFRA.BO', 'MCDHOLDING.BO', 'MCDOWELL-N.BO', 'MCL.BO', 'MCLEODRUSS.BO',
    'MCX.BO', 'MDL.BO', 'MEDANTA.BO', 'MEDICAMEQ.BO', 'MEDICO.BO',
    'MEDPLUS.BO', 'MEGASOFT.BO', 'MEGASTAR.BO', 'MELSTAR.BO', 'MENONBE.BO',
    'MEP.BO', 'MERCATOR.BO', 'METALFORGE.BO', 'METALYK.BO', 'METKORE.BO',
    'METROBRAND.BO', 'METROPOLIS.BO', 'MFL.BO', 'MFSL.BO', 'MGEL.BO',
    'MGL.BO', 'MHRIL.BO', 'MICEL.BO', 'MIDHANI.BO', 'MINDACORP.BO',
    'MINDPOOL.BO', 'MINDTECK.BO', 'MINDTREE.BO', 'MIRCELECTR.BO', 'MIRZAINT.BO',
    'MITTAL.BO', 'MMFL.BO', 'MMP.BO', 'MMTC.BO', 'MODIRUBBER.BO',
    'MODISONLTD.BO', 'MOHITIND.BO', 'MOHOTAIND.BO', 'MOIL.BO', 'MOKSH.BO',
    'MOL.BO', 'MOLDTECH.BO', 'MOLDTKPAC.BO', 'MOMAI.BO', 'MONARCH.BO',
    'MONTECARLO.BO', 'MORARJEE.BO', 'MOREPENLAB.BO', 'MOTHERSUMI.BO', 'MOTILALOFS.BO',
    'MOTOGENFIN.BO', 'MPHASIS.BO', 'MPSLTD.BO', 'MRF.BO', 'MRO-TEK.BO',
    'MRPL.BO', 'MSPL.BO', 'MSTCLTD.BO', 'MTARTECH.BO', 'MTEDUCARE.BO',
    'MTNL.BO', 'MUKANDENGG.BO', 'MUKANDLTD.BO', 'MUKTAARTS.BO', 'MUNJALAU.BO',
    'MUNJALSHOW.BO', 'MURUDCERA.BO', 'MUTHOOTCAP.BO', 'MUTHOOTFIN.BO', 'MVL.BO',
    'NACLIND.BO', 'NAGAFERT.BO', 'NAGAROIL.BO', 'NAGREEKCAP.BO', 'NAGREEKEXP.BO',
    'NAHARCAP.BO', 'NAHARINDUS.BO', 'NAHARPOLY.BO', 'NAHARSPING.BO', 'NAM-INDIA.BO',
    'NANDANI.BO', 'NATCOPHARM.BO', 'NATHBIOGEN.BO', 'NATIONALUM.BO', 'NATNLSTEEL.BO',
    'NAUKRI.BO', 'NAVA.BO', 'NAVIFIN.BO', 'NAVIGANT.BO', 'NAVINFLUOR.BO',
    'NAVINSPUB.BO', 'NAVNETEDUL.BO', 'NAZARA.BO', 'NBCC.BO', 'NBIFIN.BO',
    'NBVENTURES.BO', 'NCC.BO', 'NCLIND.BO', 'NDGL.BO', 'NDL.BO',
    'NDRAUTO.BO', 'NDTV.BO', 'NECCLTD.BO', 'NECLIFE.BO', 'NELCAST.BO',
    'NELCO.BO', 'NEOGEN.BO', 'NESCO.BO', 'NESTLEIND.BO', 'NETWORK18.BO',
    'NEULANDLAB.BO', 'NEWGEN.BO', 'NEXTMEDIA.BO', 'NFL.BO', 'NGIL.BO',
    'NH.BO', 'NHPC.BO', 'NIACL.BO', 'NIBL.BO', 'NICCO.BO',
    'NIITLTD.BO', 'NIITTECH.BO', 'NILAINFRA.BO', 'NILASPACES.BO', 'NILKAMAL.BO',
    'NIPPOBATRY.BO', 'NIRAJ.BO', 'NIRAJISPAT.BO', 'NITCO.BO', 'NITINSPIN.BO',
    'NITIRAJ.BO', 'NKIND.BO', 'NLCINDIA.BO', 'NMDC.BO', 'NOCIL.BO',
    'NOIDATOLL.BO', 'NORBTEAEXP.BO', 'NOVARTIND.BO', 'NRAIL.BO', 'NRBBEARING.BO',
    'NSIL.BO', 'NTL.BO', 'NTPC.BO', 'NUCLEUS.BO', 'NXTDIGITAL.BO',
    'OAL.BO', 'OBEROIRLTY.BO', 'OCCL.BO', 'OFSS.BO', 'OIL.BO',
    'OILCOUNTUB.BO', 'OISL.BO', 'OLECTRA.BO', 'OMAXAUTO.BO', 'OMAXE.BO',
    'OMINFRAL.BO', 'OMKARCHEM.BO', 'ONELIFECAP.BO', 'ONEPOINT.BO', 'ONGC.BO',
    'ONMOBILE.BO', 'ONWARDTEC.BO', 'OPTIEMUS.BO', 'OPTOCIRCUI.BO', 'ORBTEXP.BO',
    'ORCHPHARMA.BO', 'ORICONENT.BO', 'ORIENTABRA.BO', 'ORIENTALTL.BO', 'ORIENTBELL.BO',
    'ORIENTCEM.BO', 'ORIENTELEC.BO', 'ORIENTHOT.BO', 'ORIENTLTD.BO', 'ORIENTPPR.BO',
    'ORIENTREF.BO', 'ORISSAMINE.BO', 'ORTEL.BO', 'ORTINLABSS.BO', 'OSIAHYPER.BO',
    'OSWALAGRO.BO', 'OSWALGREEN.BO', 'OSWALSEEDS.BO', 'PAGEIND.BO', 'PAISALO.BO',
    'PALASHSECU.BO', 'PALREDTEC.BO', 'PANACEABIO.BO', 'PANACHE.BO', 'PANAMAPET.BO',
    'PANCARBON.BO', 'PANCHSHEEL.BO', 'PANELEC.BO', 'PANKAJPIYUS.BO', 'PAPERPROD.BO',
    'PARACABLES.BO', 'PARAGMILK.BO', 'PARSVNATH.BO', 'PATELENG.BO', 'PATINTLOG.BO',
    'PATSPINLTD.BO', 'PAYTM.BO', 'PBAINFRA.BO', 'PCBL.BO', 'PCJEWELLER.BO',
    'PDMJEPAPER.BO', 'PDPL.BO', 'PEARLPOLY.BO', 'PEL.BO', 'PENIND.BO',
    'PENINLAND.BO', 'PERSISTENT.BO', 'PETRONET.BO', 'PFC.BO', 'PFIZER.BO',
    'PFOCUS.BO', 'PFS.BO', 'PGEL.BO', 'PGHH.BO', 'PGHL.BO',
    'PGIL.BO', 'PHARMABE.BO', 'PHOENIXLTD.BO', 'PIDILITIND.BO', 'PIIND.BO',
    'PILANIINVS.BO', 'PILITA.BO', 'PIONDIST.BO', 'PIONEEREMB.BO', 'PITTIENG.BO',
    'PKTEA.BO', 'PLASTIBLEN.BO', 'PNB.BO', 'PNBGILTS.BO', 'PNBHOUSING.BO',
    'PNC.BO', 'PNCINFRA.BO', 'PNJINFRA.BO', 'PNSHOJI.BO', 'PODDARHOUS.BO',
    'PODDARMENT.BO', 'POKARNA.BO', 'POLYCAB.BO', 'POLYMED.BO', 'POLYPLEX.BO',
    'PONNIERODE.BO', 'POONAWALLA.BO', 'POWERGRID.BO', 'POWERINDIA.BO', 'POWERMECH.BO',
    'PPAP.BO', 'PPL.BO', 'PRABHAT.BO', 'PRADIP.BO', 'PRAENG.BO',
    'PRAJIND.BO', 'PRAKASH.BO', 'PRAKASHSTL.BO', 'PRATIBHA.BO', 'PRECAM.BO',
    'PRECISION.BO', 'PRECWIRE.BO', 'PREMEXPLN.BO', 'PREMIER.BO', 'PREMIERPOL.BO',
    'PRESSMN.BO', 'PRESTIGE.BO', 'PRICOLLTD.BO', 'PRIMESECU.BO', 'PRINCEPIPE.BO',
    'PRITIKAUTO.BO', 'PRIVISCL.BO', 'PRIVISCL.BO', 'PROZONINTU.BO', 'PRSMJOHNSN.BO',
    'PRUDENT.BO', 'PSB.BO', 'PSL.BO', 'PSPPROJECT.BO', 'PTC.BO',
    'PTL.BO', 'PUNJABCHEM.BO', 'PUNJLLOYD.BO', 'PURVA.BO', 'PUSHPREALM.BO',
    'PVRINOX.BO', 'QUESS.BO', 'QUICKHEAL.BO', 'RADAAN.BO', 'RADHIKAJWE.BO',
    'RADIANTCMS.BO', 'RADICO.BO', 'RADIOCITY.BO', 'RAILTEL.BO', 'RAIN.BO',
    'RAINBOW.BO', 'RAJESHEXPO.BO', 'RAJMET.BO', 'RAJRATAN.BO', 'RAJRAYON.BO',
    'RAJSREESUG.BO', 'RAJTV.BO', 'RAJVI.BO', 'RALLIS.BO', 'RAMANEWS.BO',
    'RAMAPHO.BO', 'RAMASTEEL.BO', 'RAMCOCEM.BO', 'RAMCOIND.BO', 'RAMCOSYS.BO',
    'RAMKY.BO', 'RAMSARUP.BO', 'RANASUG.BO', 'RANEENGINE.BO', 'RANEHOLDIN.BO',
    'RATNAMANI.BO', 'RAYMOND.BO', 'RBA.BO', 'RBL.BO', 'RBLBANK.BO',
    'RCF.BO', 'RCOM.BO', 'RECLTD.BO', 'REDINGTON.BO', 'REFEX.BO',
    'RELAXO.BO', 'RELCAPITAL.BO', 'RELIANCE.BO', 'RELIGARE.BO', 'RELINFRA.BO',
    'REMSONSIND.BO', 'RENUKA.BO', 'REPCOHOME.BO', 'REPL.BO', 'REPRO.BO',
    'RESPONIND.BO', 'REVATHI.BO', 'RGL.BO', 'RHFL.BO', 'RICHAIND.BO',
    'RICHIRICH.BO', 'RICOAUTO.BO', 'RIIL.BO', 'RITES.BO', 'RKDL.BO',
    'RKEC.BO', 'RKFORGE.BO', 'RMCL.BO', 'RML.BO', 'RNAVAL.BO',
    'ROHITFERRO.BO', 'ROHLTD.BO', 'ROLLT.BO', 'ROML.BO', 'ROSSARI.BO',
    'ROSSELLIND.BO', 'ROUTE.BO', 'RPGLIFE.BO', 'RPOWER.BO', 'RPPINFRA.BO',
    'RPSGVENT.BO', 'RSSOFTWARE.BO', 'RSWM.BO', 'RSYSTEMS.BO', 'RTNINDIA.BO',
    'RTNPOWER.BO', 'RUBYMILLS.BO', 'RUCHINFRA.BO', 'RUCHIRA.BO', 'RUCHISOYA.BO',
    'RUDRA.BO', 'RUPA.BO', 'RUSHIL.BO', 'RVHL.BO', 'RVNL.BO',
    'SABEVENTS.BO', 'SABTN.BO', 'SADBHAV.BO', 'SADBHIN.BO', 'SADHNANIQ.BO',
    'SAFARI.BO', 'SAGARDEEP.BO', 'SAGCEM.BO', 'SAH.BO', 'SAHYADRI.BO',
    'SAIL.BO', 'SAKAR.BO', 'SAKHTISUG.BO', 'SAKSOFT.BO', 'SAKUMA.BO',
    'SALASAR.BO', 'SALONA.BO', 'SALSTEEL.BO', 'SALZERELEC.BO', 'SAMBHAAV.BO',
    'SANCO.BO', 'SANDESH.BO', 'SANDHAR.BO', 'SANDUMA.BO', 'SANGAMIND.BO',
    'SANGHIIND.BO', 'SANGHVIFOR.BO', 'SANGHVIMOV.BO', 'SANGINITA.BO', 'SANOFI.BO',
    'SANWARIA.BO', 'SAPPHIRE.BO', 'SARDAEN.BO', 'SAREGAMA.BO', 'SARLAPOLY.BO',
    'SARVESHWAR.BO', 'SASKEN.BO', 'SASTASUNDR.BO', 'SATHAISPAT.BO', 'SATIA.BO',
    'SATIN.BO', 'SATINDLTD.BO', 'SAVITA.BO', 'SBCL.BO', 'SBICARD.BO',
    'SBILIFE.BO', 'SBIN.BO', 'SCAPDVR.BO', 'SCHAEFFLER.BO', 'SCHAND.BO',
    'SCHNEIDER.BO', 'SCI.BO', 'SCILAL.BO', 'SDBL.BO', 'SEAMECLTD.BO',
    'SECURCRED.BO', 'SECURKLOUD.BO', 'SEJALLTD.BO', 'SELAN.BO', 'SELMC.BO',
    'SEMAC.BO', 'SEPC.BO', 'SEPOWER.BO', 'SEQUENT.BO', 'SERVOTECH.BO',
    'SESHAPAPER.BO', 'SETCO.BO', 'SETUINFRA.BO', 'SEYAIND.BO', 'SEZAL.BO',
    'SFL.BO', 'SGL.BO', 'SGRENER.BO', 'SGS.BO', 'SHABCHM.BO',
    'SHAHALLOYS.BO', 'SHAH.BO', 'SHAILY.BO', 'SHAKTIPUMP.BO', 'SHALBY.BO',
    'SHALPAINTS.BO', 'SHANKARA.BO', 'SHANTI.BO', 'SHANTIGEAR.BO', 'SHARDACROP.BO',
    'SHARDAMOTR.BO', 'SHAREINDIA.BO', 'SHARIKA.BO', 'SHARONBIO.BO', 'SHARYAN.BO',
    'SHEMAROO.BO', 'SHIL.BO', 'SHILPAMED.BO', 'SHIRPUR-G.BO', 'SHIVAMAUTO.BO',
    'SHIVAMILLS.BO', 'SHIVATEX.BO', 'SHK.BO', 'SHOPERSTOP.BO', 'SHRADHA.BO',
    'SHREDIGCEM.BO', 'SHREECEM.BO', 'SHREEGANES.BO', 'SHREERAMA.BO', 'SHREESHAY.BO',
    'SHRENIK.BO', 'SHREYANIND.BO', 'SHREYAS.BO', 'SHRIPISTON.BO', 'SHRIRAMFIN.BO',
    'SHRIRAMPPS.BO', 'SHYAMCENT.BO', 'SHYAMTEL.BO', 'SICAGEN.BO', 'SIDDHIKA.BO',
    'SIEMENS.BO', 'SIGACHI.BO', 'SIGIND.BO', 'SIKKO.BO', 'SIL.BO',
    'SILGO.BO', 'SILINV.BO', 'SILLYMONKS.BO', 'SILVERTOUCH.BO', 'SIMBHALS.BO',
    'SIMPLEXINF.BO', 'SINTERCOM.BO', 'SINTEX.BO', 'SIRCA.BO', 'SIS.BO',
    'SITINET.BO', 'SIYSIL.BO', 'SJS.BO', 'SJVN.BO', 'SKFINDIA.BO',
    'SKIL.BO', 'SKIPPER.BO', 'SKMEGGPROD.BO', 'SKP.BO', 'SMARTLINK.BO',
    'SMCGLOBAL.BO', 'SMLISUZU.BO', 'SMLT.BO', 'SMSLIFE.BO', 'SMSPHARMA.BO',
    'SNOWMAN.BO', 'SOBHA.BO', 'SOLARA.BO', 'SOLARINDS.BO', 'SOMANYCERA.BO',
    'SOMATEX.BO', 'SOMICONVEY.BO', 'SONACOMS.BO', 'SONAHISONA.BO', 'SONALIS.BO',
    'SONATSOFTW.BO', 'SORILINFRA.BO', 'SOTL.BO', 'SOUTHBANK.BO', 'SOUTHWEST.BO',
    'SPAL.BO', 'SPANDANA.BO', 'SPARC.BO', 'SPECIALITY.BO', 'SPENCERS.BO',
    'SPENTEX.BO', 'SPIC.BO', 'SPICEJET.BO', 'SPLIL.BO', 'SPMLINFRA.BO',
    'SPTL.BO', 'SPYL.BO', 'SREEL.BO', 'SREINFRA.BO', 'SRF.BO',
    'SRHHYPOLTD.BO', 'SRIPIPES.BO', 'SRIVASAVI.BO', 'SRPL.BO', 'SRTRANSFIN.BO',
    'SSWL.BO', 'STAMPEDE.BO', 'STAR.BO', 'STARCEMENT.BO', 'STARPAPER.BO',
    'STARTECK.BO', 'STCINDIA.BO', 'STEELCITY.BO', 'STEELXIND.BO', 'STEL.BO',
    'STERTOOLS.BO', 'STINDIA.BO', 'STLTECH.BO', 'STOVEKRAFT.BO', 'STYLAMIND.BO',
    'STYRENIX.BO', 'SUBCAPCITY.BO', 'SUBEXLTD.BO', 'SUBROS.BO', 'SUDARSCHEM.BO',
    'SUJANAUNI.BO', 'SUJLON.BO', 'SUKHJITS.BO', 'SULA.BO', 'SULABHENG.BO',
    'SULZER.BO', 'SUMEETINDS.BO', 'SUMICHEM.BO', 'SUMMITSEC.BO', 'SUNCLAYLTD.BO',
    'SUNDARAM.BO', 'SUNDARMFIN.BO', 'SUNDARMHLD.BO', 'SUNDRMBRAK.BO', 'SUNDRMFAST.BO',
    'SUNFLAG.BO', 'SUNPHARMA.BO', 'SUNTECK.BO', 'SUNTV.BO', 'SUPERHOUSE.BO',
    'SUPERSPIN.BO', 'SUPPETRO.BO', 'SUPRAJIT.BO', 'SUPREMEENG.BO', 'SUPREMEIND.BO',
    'SUPREMEINF.BO', 'SUPRIYA.BO', 'SURAJEST.BO', 'SURANASOL.BO', 'SURANAT&P.BO',
    'SURYALAXMI.BO', 'SURYAROSNI.BO', 'SURYODAY.BO', 'SUTLEJTEX.BO', 'SUULD.BO',
    'SUVEN.BO', 'SUVENPHAR.BO', 'SUVIDHAA.BO', 'SUYOG.BO', 'SUZLON.BO',
    'SVLL.BO', 'SVPGLOB.BO', 'SWELECTES.BO', 'SWSOLAR.BO', 'SWANENERGY.BO',
    'SWARAJENG.BO', 'SWELECTES.BO', 'SWSOLAR.BO', 'SYMPHONY.BO', 'SYNCOM.BO',
    'SYNDIBANK.BO', 'SYNGENE.BO', 'SYSCHEM.BO', 'SYSTANGO.BO', 'TAAZAINT.BO',
    'TAJGVK.BO', 'TAKE.BO', 'TALBROAUTO.BO', 'TALWALKARS.BO', 'TALWGYM.BO',
    'TANLA.BO', 'TANTIACONS.BO', 'TANVI.BO', 'TAPIFRUIT.BO', 'TARAPUR.BO',
    'TARC.BO', 'TARMAT.BO', 'TARSONS.BO', 'TASTYBITE.BO', 'TATACHEM.BO',
    'TATACOFFEE.BO', 'TATACOMM.BO', 'TATACONSUM.BO', 'TATAELXSI.BO', 'TATAINVEST.BO',
    'TATAMETALI.BO', 'TATAMOTORS.BO', 'TATAMTRDVR.BO', 'TATAPOWER.BO', 'TATASTEEL.BO',
    'TATASTLBSL.BO', 'TATASTLLP.BO', 'TATVA.BO', 'TBZ.BO', 'TCI.BO',
    'TCIDEVELOP.BO', 'TCIEXP.BO', 'TCIFINANCE.BO', 'TCNSBRANDS.BO', 'TCPLPACK.BO',
    'TCS.BO', 'TDPOWERSYS.BO', 'TEAMLEASE.BO', 'TECHIN.BO', 'TECHM.BO',
    'TECHNOE.BO', 'TECHNOFAB.BO', 'TEGA.BO', 'TEJASNET.BO', 'TEJNAKSH.BO',
    'TEMBO.BO', 'TERASOFT.BO', 'TEXINFRA.BO', 'TEXMOPIPES.BO', 'TEXRAIL.BO',
    'TFCILTD.BO', 'TFL.BO', 'TGBHOTELS.BO', 'THANGAMAYL.BO', 'THEINVEST.BO',
    'THEJO.BO', 'THEMISMED.BO', 'THERMAX.BO', 'THIRUSUGAR.BO', 'THOMASCOOK.BO',
    'THOMASCOTT.BO', 'THYROCARE.BO', 'TI.BO', 'TIDEWATER.BO', 'TIIL.BO',
    'TIINDIA.BO', 'TIJARIA.BO', 'TIL.BO', 'TILAK.BO', 'TIMESGTY.BO',
    'TIMETECHNO.BO', 'TIMEXGROUP.BO', 'TIMKEN.BO', 'TINPLATE.BO', 'TIPSINDLTD.BO',
    'TIRUMALCHM.BO', 'TIRUPATIFL.BO', 'TIRUPATI.BO', 'TITAN.BO', 'TMB.BO',
    'TNPETRO.BO', 'TNPL.BO', 'TNTELE.BO', 'TOKYOPLAST.BO', 'TORNTPHARM.BO',
    'TORNTPOWER.BO', 'TOTAL.BO', 'TOUCHWOOD.BO', 'TPLPLASTEH.BO', 'TREEHOUSE.BO',
    'TREJHARA.BO', 'TRENT.BO', 'TRF.BO', 'TRIDENT.BO', 'TRIGYN.BO',
    'TRIL.BO', 'TRITURBINE.BO', 'TRIVENI.BO', 'TRU.BO', 'TTKHLTCARE.BO',
    'TTKPRESTIG.BO', 'TTL.BO', 'TTML.BO', 'TV18BRDCST.BO', 'TVSELECT.BO',
    'TVSMOTOR.BO', 'TVSSRICHAK.BO', 'TVTODAY.BO', 'TWL.BO', 'UBL.BO',
    'UCALFUEL.BO', 'UCL.BO', 'UCOBANK.BO', 'UDAICEMENT.BO', 'UDL.BO',
    'UDS.BO', 'UFLEX.BO', 'UFO.BO', 'UGARSUGAR.BO', 'UGROCAP.BO',
    'UJAAS.BO', 'UJJIVAN.BO', 'UJJIVANSFB.BO', 'ULTRACEMCO.BO', 'UMANGDAIRY.BO',
    'UMESLTD.BO', 'UNICHEMLAB.BO', 'UNIDT.BO', 'UNIENTER.BO', 'UNIONBANK.BO',
    'UNIPLY.BO', 'UNITECH.BO', 'UNITEDTEA.BO', 'UNITY.BO', 'UNIVASTU.BO',
    'UNIVCABLES.BO', 'UNIVPHOTO.BO', 'UPL.BO', 'URJA.BO', 'URJAGLOBAUX.BO',
    'USHAMART.BO', 'USHERAGRO.BO', 'UTTAMSTL.BO', 'UTTAMSUGAR.BO', 'V2RETAIL.BO',
    'VADILALIND.BO', 'VAIBHAVGBL.BO', 'VAISHALI.BO', 'VAKRANGEE.BO', 'VALIANTORG.BO',
    'VARDHACRLC.BO', 'VARDHAMAN.BO', 'VARROC.BO', 'VASCONEQ.BO', 'VASWANI.BO',
    'VBL.BO', 'VEDL.BO', 'VENKEYS.BO', 'VENUSREM.BO', 'VERTOZ.BO',
    'VESUVIUS.BO', 'VETO.BO', 'VGUARD.BO', 'VHL.BO', 'VICEROY.BO',
    'VIDEOIND.BO', 'VIDHIING.BO', 'VIJAYABANK.BO', 'VIJAYATEX.BO', 'VIJIFIN.BO',
    'VIKASECO.BO', 'VIKASLIFE.BO', 'VIKASPROP.BO', 'VIKASWSP.BO', 'VIMTALABS.BO',
    'VINATIORGA.BO', 'VINDHYATEL.BO', 'VINEETLAB.BO', 'VINNY.BO', 'VINYLINDIA.BO',
    'VIPCLOTHNG.BO', 'VIPIND.BO', 'VIPULLTD.BO', 'VISAKAIND.BO', 'VISASTEEL.BO',
    'VISESHINFO.BO', 'VISHAL.BO', 'VISHNU.BO', 'VISHWARAJ.BO', 'VIVIDHA.BO',
    'VIVIMEDLAB.BO', 'VLSFINANCE.BO', 'VMART.BO', 'VOLTAMP.BO', 'VOLTAS.BO',
    'VRLLOG.BO', 'VSSL.BO', 'VSTIND.BO', 'VSTTILLERS.BO', 'VTL.BO',
    'WABAG.BO', 'WABCOINDIA.BO', 'WALCHANNAG.BO', 'WANBURY.BO', 'WATERBASE.BO',
    'WEALTH.BO', 'WEBELSOLAR.BO', 'WEIZMANN.BO', 'WEL.BO', 'WELCORP.BO',
    'WELENT.BO', 'WELINV.BO', 'WELSPUNIND.BO', 'WENDT.BO', 'WESTLIFE.BO',
    'WHEELS.BO', 'WHIRLPOOL.BO', 'WILLAMAGOR.BO', 'WINDMACHIN.BO', 'WIPL.BO',
    'WIPRO.BO', 'WOCKPHARMA.BO', 'WONDERLA.BO', 'WORTH.BO', 'WSI.BO',
    'WSTCSTPAPR.BO', 'XCHANGING.BO', 'XELPMOC.BO', 'XPROINDIA.BO', 'YAARII.BO',
    'YESBANK.BO', 'YUKEN.BO', 'ZAGGLE.BO', 'ZEEL.BO', 'ZEELEARN.BO',
    'ZEEMEDIA.BO', 'ZENITHEXPO.BO', 'ZENITHSTL.BO', 'ZENSARTECH.BO', 'ZENTEC.BO',
    'ZFCVINDIA.BO', 'ZICOM.BO', 'ZIMLAB.BO', 'ZODIAC.BO', 'ZODIACLOTH.BO',
    'ZOMATO.BO', 'ZOTA.BO', 'ZUARI.BO', 'ZUARIGLOB.BO', 'ZYDUSLIFE.BO',
    'ZYDUSWELL.BO'
]

# Combined stock list for monitoring
ALL_STOCKS = INDIAN_STOCKS + BSE_STOCKS


def download_intraday(ticker: str, interval: str = "15m", period: str = "5d") -> pd.DataFrame:
    """Download intraday OHLCV data for the given ticker."""
    try:
        data = yf.Ticker(ticker).history(interval=interval, period=period, auto_adjust=False)
        if data.empty:
            return pd.DataFrame()
        data = data.rename(columns={"Open": "open", "High": "high", "Low": "low", "Close": "close", "Volume": "volume"})
        data = data[["open", "high", "low", "close", "volume"]]
        data = data.dropna()
        return data
    except Exception as e:
        print(f"Error downloading {ticker}: {e}")
        return pd.DataFrame()


def download_intraday_batch(tickers: list, interval: str = "15m", period: str = "5d") -> dict:
    """Download intraday data for a batch of tickers using yfinance batch download."""
    results = {}
    if not tickers:
        return results

    try:
        raw = yf.download(tickers, interval=interval, period=period, group_by='ticker', auto_adjust=False, threads=True)
        if raw.empty:
            return results

        def normalize_frame(df: pd.DataFrame) -> pd.DataFrame:
            df = df.rename(columns={"Open": "open", "High": "high", "Low": "low", "Close": "close", "Volume": "volume"})
            df = df[["open", "high", "low", "close", "volume"]]
            return df.dropna()

        if isinstance(raw.columns, pd.MultiIndex):
            for ticker in tickers:
                if ticker in raw.columns.levels[0]:
                    ticker_df = raw[ticker].copy()
                    cleaned = normalize_frame(ticker_df)
                    if not cleaned.empty:
                        results[ticker] = cleaned
        else:
            cleaned = normalize_frame(raw)
            if len(tickers) == 1:
                results[tickers[0]] = cleaned
    except Exception as e:
        print(f"Batch download error for {tickers[:5]}...: {e}")

    return results


def download_intraday_chunks(stock_list: list, interval: str = "15m", period: str = "5d", chunk_size: int = 50) -> dict:
    """Download data in chunks for a large list of tickers."""
    all_data = {}
    if not stock_list:
        return all_data

    def download_batch(batch):
        return download_intraday_batch(batch, interval, period)

    max_workers = min(4, max(1, len(stock_list) // chunk_size))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(download_batch, stock_list[start:start + chunk_size])
                   for start in range(0, len(stock_list), chunk_size)]
        for future in as_completed(futures):
            try:
                batch_data = future.result()
                all_data.update(batch_data)
            except Exception as e:
                print(f"Error downloading chunk: {e}")
    return all_data


def download_multiple_stocks(stock_list: list, interval: str = "15m", period: str = "5d") -> dict:
    """Download data for multiple stocks."""
    return download_intraday_chunks(stock_list, interval, period)


def add_direction_label(df: pd.DataFrame, horizon: int = 1) -> pd.DataFrame:
    """Label the next bar as up or down."""
    df = df.copy()
    df["next_close"] = df["close"].shift(-horizon)
    df["direction"] = (df["next_close"] > df["close"]).astype(int)
    df = df.dropna()
    return df


def get_latest_price(ticker: str) -> dict:
    """Get latest price info for a ticker."""
    try:
        stock = yf.Ticker(ticker)
        history = stock.history(period="2d", interval="1m")
        if not history.empty:
            latest = history.iloc[-1]
            if len(history) >= 2:
                prev_close = history['Close'].iloc[-2]
            else:
                prev_close = latest['Open']
            change = latest['Close'] - prev_close
            change_percent = (change / prev_close) * 100 if prev_close else 0.0
            return {
                'symbol': ticker.replace('.NS', ''),
                'price': latest['Close'],
                'change': change,
                'change_percent': change_percent,
                'volume': latest['Volume'],
                'timestamp': latest.name
            }
    except Exception as e:
        print(f"Error getting latest price for {ticker}: {e}")
    return None
