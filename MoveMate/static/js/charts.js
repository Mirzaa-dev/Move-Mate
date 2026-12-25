fetch('/api/progress').then(r=>r.json()).then(d=>{
 tb.textContent=d.total_breaks;tm.textContent=d.total_minutes;te.textContent=d.total_exercises;
 if(!d.total_breaks&&!d.total_exercises){empty.classList.remove('d-none');return}
 const days=[...Array(7)].map((_,i)=>{const x=new Date();x.setDate(x.getDate()-6+i);return x.toISOString().slice(0,10)});
 new Chart(c1,{type:'bar',data:{labels:days,datasets:[{label:'Breaks',data:days.map(x=>d.days[x]||0),backgroundColor:'#69B99D'}]},options:{scales:{y:{beginAtZero:true,ticks:{precision:0}}}}});
 new Chart(c2,{type:'doughnut',data:{labels:Object.keys(d.categories),datasets:[{data:Object.values(d.categories),backgroundColor:['#69B99D','#A7DCC5','#DDF3E9','#8ccbb4','#4f9d82','#c3e8d7']}]}})});
