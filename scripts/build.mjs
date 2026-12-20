import {Workbook,SpreadsheetFile,FileBlob} from '@oai/artifact-tool'
import fs from 'node:fs/promises'
const {R,A,S,pool,fx,defaults,base}=JSON.parse(await fs.readFile('data/processed/model.json','utf8'))
const wb=Workbook.create(), ids=Object.keys(A.data), letters='CDEFGHIJKL'.split(''), opp=ids.map(id=>pool.find(r=>r.编号===id)), tabs=['决策','输入','情景','核算','评分','依据']
const [out,inp,sc,b,score,src]=tabs.map(x=>wb.worksheets.add(x))
const r=(s,a)=>s.getRange(a), val=(s,a,x)=>r(s,a).values=[[x]], f=(s,a,x)=>r(s,a).formulas=[['='+x]]
const font=(color,bold=false,size=10)=>({name:'Helvetica Neue',color,bold,size})
const num='#,##0.00;(#,##0.00);"-"',pct='0.0%;(0.0%);0.0%',integer='0;(0);0'
function band(s,addr){let z=r(s,addr);z.format.fill='#DCEBEF';z.format.font=font('#153D50',true);z.format.rowHeight=26;z.format.horizontalAlignment='center';let a='A'+addr.match(/[0-9]+/)[0];val(s,a,'x');r(s,a).format.font=font('#D0DCE0')}
function edit(s,addr){r(s,addr).format.fill='#FFF0C7';r(s,addr).format.font=font('#164FCC')}
function warn(s,addr,formula){r(s,addr).conditionalFormats.addCustom(formula,{fill:'#FCE0D9',font:{bold:true,color:'#942413'}})}
function init(s,name,title,end,last){
 s.showGridLines=false;let z=r(s,'A1:'+end+last);z.format.font=font('#143345');z.format.columnWidth=15;z.format.rowHeight=21;z.format.verticalAlignment='center'
 r(s,'A1').format.columnWidth=2;r(s,'B1').format.columnWidth=27
 val(s,'B2',title);val(s,'B3',name);r(s,'B2').format.font=font('#114258',true,14);r(s,'B2').format.rowHeight=29;r(s,'B2:'+end+'2').format.borders={bottom:{style:'thin',color:'#82ACB9'}}
 val(s,'B5','测算情景');if(s===out){val(s,'C5',R.scenarios[0]);edit(s,'C5');r(s,'C5').dataValidation={rule:{type:'list',values:R.scenarios}}}else{f(s,'C5',"'决策'!C5");r(s,'C5').format.font=font('#087B52',true)}
 r(s,'C5').format.horizontalAlignment='center';r(s,'C5').format.borders={preset:'outside',style:'dashed',color:'#67959A'}
 if(s!==out&&s!==sc&&s!==src){s.freezePanes.freezeRows(7);s.freezePanes.freezeColumns(2);r(s,'B7:L7').values=[['机会编号',...ids]];band(s,'B7:L7');r(s,'C8:L'+last).format.horizontalAlignment='right';r(s,'C8:L'+last).setNumberFormat(num)}
}
init(out,tabs[0],'广州定制印刷的兼职回报（元，所得税前）','M',26)
init(inp,tabs[1],'单笔报价与月度经营参数','L',39)
init(sc,tabs[2],'各情景相对于输入值的变化','J',15)
init(b,tabs[3],'从单笔履约到月度收益（人民币）','L',34)
init(score,tabs[4],'机会评分与资金门槛','M',26)
init(src,tabs[5],'规格与价格的取值依据','F',23)
const labels=(s,n,arr)=>r(s,'B'+n+':B'+(n+arr.length-1)).values=arr.map(x=>[x])
val(out,'E5','10 个候选单独测算，均缺工厂锁价和真实转化率。名次按综合分更新，行序固定。')
val(inp,'E5','第 10 至 14 行填原币，其余金额均为人民币。按整单填写印费。')
val(b,'E5','时间成本含固定开发工时。税后仅为自设有效税率下的演示。')
val(score,'E5','净利与资金按下方门槛自动计算。其余为研究判断，每项 0 至 5 分。')
val(src,'E5','所有金额均为试算输入。来源编号对应来源登记表。')
f(sc,'D5','MATCH(C5,B9:B11,0)');val(sc,'F5','外币倍数只作用于外币订单。工时倍数只影响逐单时间。')
r(sc,'B7:J7').values=[['驱动参数',...A.drivers]];band(sc,'B7:J7')
r(sc,'B9:J11').values=A.cases.map((v,i)=>[R.scenarios[i],...v]);edit(sc,'C9:J11');val(sc,'B8','当前值');r(sc,'C8:J11').setNumberFormat(pct)
for(const x of letters.slice(0,8))f(sc,x+8,'CHOOSE($D$5,'+x+'9,'+x+'10,'+x+'11)')
r(sc,'B8:J8').format.fill='#E2F4F0';val(sc,'B13','当前情景有效')
f(sc,'C13','IF(AND(CHOOSE(D5,COUNT(C9:J9),COUNT(C10:J10),COUNT(C11:J11))=8,MIN(C8:H8)>0,J8>0,ABS(I8)<=1),1,0)')
labels(inp,8,['成交币种','每原币折元',...A.columns,'输入有效（1 为有效）'])
r(inp,'C8:L37').values=[ids.map(k=>A.data[k].cur),ids.map(k=>fx[A.data[k].cur]),...A.columns.map((_,i)=>ids.map(k=>A.data[k].inputs[i]))]
edit(inp,'C9:L37');r(inp,'C9:L9').setNumberFormat('0.000000');for(let n of [22,23,25,26,27,28,37])r(inp,'C'+n+':L'+n).setNumberFormat(pct)
r(inp,'C31:L31').setNumberFormat(integer);r(inp,'C38:L38').setNumberFormat(integer);warn(inp,'C38:L38','=C38=0')
labels(b,8,['折算汇率','本月订单','单笔收入','印制费','跨境运费','生产及履约','预付变动支出','收入扣费比例','预计重印损耗','现金变动合计','单笔贡献','月营收','月现金净利','月投入小时','月经济净利','单笔现金净利','现金净利率','经济净利率','实际时薪','现金保本单数','周转占用','启动资金','首月全损压力','税后现金示例','经济保本客单','获客费上限','印费上限'])
for(let n of [18,20,22,26,29,32])r(b,'B'+n+':L'+n).format.fill='#E2F4F0'
for(let n of [15,24,25])r(b,'C'+n+':L'+n).setNumberFormat(pct)
for(let n of [9,27])r(b,'C'+n+':L'+n).setNumberFormat(integer)
warn(b,'C22:L22','=C22<0')
labels(score,8,[...S.keys,'综合分','动态名次','数据可信度 / 100'])
val(score,'M7','权重');band(score,'M7:M7');r(score,'M8:M17').values=S.weights.原始.map(x=>[x]);edit(score,'M8:M17');f(score,'M18','SUM(M8:M17)')
val(score,'B22','净利率下界（1 至 5 分）');r(score,'C22:G22').values=[S.margin];r(score,'C22:G22').setNumberFormat(pct)
val(score,'B23','资金上限（5 至 1 分）');r(score,'C23:G23').values=[S.capital];r(score,'C23:G23').setNumberFormat(integer)
r(score,'C8:L20').setNumberFormat(integer);r(score,'C18:L18').setNumberFormat(num);r(score,'B18:L19').format.fill='#E2F4F0'
for(let a of ['C8:L8','C10:L13','C15:L17']){edit(score,a);score.dataValidations.add({range:a,rule:{type:'whole',operator:'between',formula1:0,formula2:5}})}
r(out,'B7:M7').values=[['市场与产品','名次','评分','可信度','单净利','净利率','月现金','月经济','月小时','时薪','启动资金','当前判断']];band(out,'B7:M7')
r(out,'B1').format.columnWidth=40;r(out,'M1').format.columnWidth=19;r(out,'C8:L17').format.horizontalAlignment='right';r(out,'C8:L17').setNumberFormat(num);r(out,'G8:G17').setNumberFormat(pct);r(out,'C8:C17').setNumberFormat(integer);r(out,'E8:E17').setNumberFormat(integer)
warn(out,'H8:I17','=H8<0');r(out,'M8:M17').format.horizontalAlignment='center'
r(src,'B7:F7').values=[['机会','客户','证据编号','输入依据（原币售价，印费为元）','主要风险']];band(src,'B7:F7')
for(let [cell,w] of [['C1',21],['D1',32],['E1',47],['F1',30]])r(src,cell).format.columnWidth=w
r(src,'B8:F17').format.wrapText=true;r(src,'B8:F17').format.rowHeight=40
for(let [i,x] of letters.entries()){
 const id=ids[i],o=opp[i],row=i+8, v=A.data[id], I="'输入'!"+x, Q="'情景'!",B="'核算'!"+x,T="'评分'!"+x
 f(inp,x+38,`IF(AND(COUNT(${x}9:${x}37)=29,MIN(${x}9:${x}37)>=0,${x}9>0,${x}31=INT(${x}31),MAX(${x}22:${x}23,${x}25:${x}28,${x}37)<=1,${Q}$C$13=1),1,0)`)
 const forms=[`${I}9*IF(${I}8="CNY",1,${Q}$H$8)`,`ROUND(${I}31*${Q}$C$8,0)`,`(${I}10*${Q}$D$8+SUM(${I}11:${x}14))*@8`,`${I}15*${Q}$E$8`,`${I}20*${Q}$F$8`,`@11+@12+SUM(${I}18:${x}19)+${I}21`,`@13+SUM(${I}16:${x}17)+${I}24*${Q}$G$8+${I}29`,`SUM(${I}22:${x}23)+SUM(${I}25:${x}26)+MAX(0,${I}27+${Q}$I$8)`,`@13*${I}28`,'@14+@10*@15+@16','@10-@17','@9*@10',`@18*@9-${I}30`,`${I}33+@9*${I}32*${Q}$J$8/60`,`@20-@21*${I}34`,'IF(@9>0,@20/@9,"n.a.")','IF(@19>0,@20/@19,"n.a.")','IF(@19>0,@22/@19,"n.a.")','IF(@21>0,@20/@21,"n.a.")',`IF(@18>0,ROUNDUP(${I}30/@18,0),"无法靠增量")`,`ROUNDUP(@9*${I}35/30,0)*@14`,`@28+${I}30+${I}36`,`${I}36+${I}30+@9*(@14+@10*(SUM(${I}22:${x}23)+SUM(${I}25:${x}26))+@13)`,`@20-MAX(@20,0)*${I}37`,`IF(AND(@9>0,@15<1),(@14+@16+(${I}30+@21*${I}34)/@9)/(1-@15),"n.a.")`,`IF(@9>0,${I}24*${Q}$G$8+@22/@9,"n.a.")`,`IF(@9>0,@11+@22/@9/(1+${I}28),"n.a.")`]
 r(b,x+'8:'+x+'34').formulas=forms.map(z=>['=IF('+I+'38=1,'+z.replaceAll('@',x)+',"缺输入")'])
 r(b,x+'8:'+x+'34').format.font=font('#007553')
 for(let [k,n] of [...o.评分向量].entries())if(k!==1&&k!==6)val(score,x+(8+k),+n)
 f(score,x+9,`IF(${I}38=0,"待补",IF(${B}19>0,COUNTIF($C$22:$G$22,"<="&${B}25),0))`)
 f(score,x+14,`IF(${I}38=0,"待补",COUNTIF($C$23:$G$23,">="&${B}29))`)
 f(score,x+18,`IF(AND(COUNT(${x}8:${x}17)=10,MIN(${x}8:${x}17)>=0,MAX(${x}8:${x}17)<=5,COUNT(M8:M17)=10,MIN(M8:M17)>=0,M18>0),ROUND(SUMPRODUCT(${x}8:${x}17,$M$8:$M$17)*20/$M$18,4),"待补")`)
 f(score,x+19,`IF(COUNT($C18:$L18)=10,COUNTIF($C18:$L18,">"&${x}18)+COUNTIF($C18:${x}18,${x}18),"待补")`)
 val(score,x+20,base.find(a=>a.编号===id).可信度)
 val(out,'B'+row,id+' '+o.市场.replace('中国','')+' '+o.产品与每单数量);if(i%2===0)r(out,'B'+row+':M'+row).format.fill='#F0F6F8'
 r(out,'C'+row+':L'+row).formulas=[[T+19,T+18,T+20,...[23,24,20,22,21,26,29].map(k=>B+k)].map(z=>'='+z)]
 f(out,'M'+row,`IF(COUNT(C${row}:D${row})<2,"待补参数",IF(H${row}<=0,"现金未回本",IF(I${row}<=0,"时间未回本","待验证")))`)
 r(src,'B'+row+':F'+row).values=[[id+' '+o.市场,o.客户,o.证据,v.ref,o.主要风险]]
}
for(let [i,t] of ['先在输入表改整单成本、售价和单量，再在此表切换情景。评分表可调整权重。','月经济利润已扣个人时间成本。启动资金含周转、首月固定费和一次性支出。','排名只覆盖已测算的 10 项。可信度独立计分。合规、工时与资金条件须另审。','香港用 HKD，新加坡用 SGD，英国用 GBP，日本用 JPY，内地用 CNY。'].entries())val(out,'B'+(19+i),t)
val(src,'B19','外汇采用欧洲央行 2026 年 12 月 18 日参考值。实收汇率、税费与物流需更新。')
val(src,'B20','1688 定制报价缺失。依据栏使用公开供应商价格和情景假设，完整链接及日期见 source_registry.csv。')
r(b,'C8:L8').setNumberFormat('0.000000');wb.recalculate()
console.log((await wb.inspect({kind:'region',sheetId:'决策',range:'B7:M10',maxChars:850})).ndjson)
let dest='.build/market_analysis.xlsx'
await (await SpreadsheetFile.exportXlsx(wb)).save(dest)
for(let [i,s] of tabs.entries()){
 const p=await wb.render({sheetName:s,range:['A1:M22','A1:F14','A1:J13','A1:F13','A1:M23','A1:F12'][i],scale:.85,format:'png'})
 await fs.writeFile('.build/p'+i+'.png',new Uint8Array(await p.arrayBuffer()))
}
await fs.copyFile(dest,'outputs/market_analysis.xlsx');let back=await SpreadsheetFile.importXlsx(await FileBlob.load(dest))
const get=(i,c)=>back.worksheets.getItem(tabs[i]).getRange(c)
console.log((await back.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!',options:{useRegex:true,maxResults:4},maxChars:400})).ndjson)
console.log(get(0,'C8:M10').values)
for(let [i,x] of letters.entries()){
 let result=get(0,'C'+(i+8)+':L'+(i+8)).values[0],ref=base.find(r=>r.编号===ids[i])
 if(result[0]!==ref.排名||Math.abs(result[5]-defaults[i].月现金)>.001)throw Error(ids[i]+' mismatch '+result)
}
for(let [s,c,v] of [[0,'C5','乐观'],[0,'C5','悲观'],[0,'C5','基准'],[1,'C10',680],[1,'C15',null],[1,'C15',0],[1,'C31',0],[2,'E11',null],[0,'C5','悲观']]){
 get(s,c).values=[[v]];back.recalculate();console.log(c,v,get(0,'C8:M8').values[0].join(','))
}

