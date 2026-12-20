from normalize_data import *
import math
def calc(id,m,q=None):
    d=A['data'][id]; cur=d['cur']
    p,ship,art,extra,other,c,plate,design,pack,dom,inter,store,fee,pay,cac,conv,tax,refund,redo,cs,fixed,n,mins,h,w,days,setup,it=d['inputs']
    volume,sale,prod,freight,ads,rate,loss,time=m
    n=math.floor(n*volume+.5) if q is None else q
    x=fx[cur]*(1 if cur=='CNY' else rate)
    rev=(p*sale+ship+art+extra+other)*x
    goods=c*prod+pack+dom+inter*freight+store
    out=goods+plate+design+cac*ads+cs
    prop=fee+pay+conv+tax+max(0,refund+loss)
    variable=out+rev*prop+goods*redo
    cm=rev-variable;cash=n*cm-fixed;hours=h+n*mins*time/60
    econ=cash-w*hours;capital=math.ceil(n*days/30)*out
    return dict(编号=id,月单=n,客单=rev,履约毛利率=(rev-goods-plate-design)/rev if rev else None,现金变动=variable,贡献=cm,现金保本单=math.ceil(fixed/cm) if cm>0 else '无法靠增量',月营收=n*rev,月现金=cash,月经济=econ,月小时=hours,实际时薪=cash/hours if hours else None,单净=cash/n if n else None,单经济=econ/n if n else None,净利率=cash/n/rev if n and rev else None,经济净利率=econ/n/rev if n and rev else None,资金占用=capital,初始资金=setup+fixed+capital,全损压力=setup+fixed+n*(out+rev*(fee+pay+conv+tax)+goods),税后示例=cash-max(0,cash)*it,经济保本客单=(out+goods*redo+w*mins*time/60+(fixed+h*w)/n)/(1-prop) if n and prop<1 else None,经济获客上限=cac*ads+econ/n if n else None,经济印费上限=c*prod+econ/n/(1+redo) if n else None,去设计收入月经济=econ-art*x*(1-prop)*n)
def fmt(row): return {k:round(v,5) if isinstance(v,float) else v for k,v in row.items()}
def scenarios():
    return [fmt(dict(情景=R['scenarios'][i],**calc(id,m,n))) for id in A['data'] for i,m in enumerate(A['cases']) for n in [None,*[q for q in R['volumes'] if q!=calc(id,m)['月单']]]]
if __name__=='__main__':save('scenarios',scenarios())

