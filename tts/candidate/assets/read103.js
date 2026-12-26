'use strict';
const read103Gloss={en:{valley:'valle',path:'sendero',leads:'conduce',quiet:'tranquilo',cross:'cruzar',bridge:'puente',river:'río',journey:'viaje',peaceful:'en paz',sunset:'atardecer',mill:'molino',wake:'despertar',early:'temprano',window:'ventana',breath:'respiración',cool:'fresco',warm:'cálido',before:'antes de',leave:'salir',bakery:'panadería',rolls:'panecillos',baker:'panadero/a',boots:'botas',snow:'nieve',sidewalk:'acera',slippery:'resbaladizo',coat:'abrigo',suitcase:'maleta',baggage:'equipaje',tag:'etiqueta',steps:'pasos',news:'novedades',although:'aunque',instead:'en lugar de',blaming:'culpar',incomplete:'incompleta',advance:'antelación',subtitles:'subtítulos',recognized:'reconocí',shift:'turno',checklist:'lista de comprobación',fails:'no supera',issue:'problema',release:'liberar',resolved:'resuelto',despite:'a pesar de',commute:'trayecto al trabajo',rushing:'apresurarse',suited:'se adaptaba',rehearsed:'ensayó',cue:'señal',rhythm:'ritmo',noticeably:'notablemente',merits:'méritos',concerned:'preocupado',evidence:'evidencia',compromise:'comprometer',phased:'por etapas',outcome:'resultado',headline:'titular',distinguish:'distinguir',causation:'causalidad',nuance:'matiz',qualified:'matizó',restraint:'moderación',persuasive:'persuasivo',humility:'humildad'},fr:{café:'café',tasse:'taza',dehors:'afuera',matins:'mañanas',collègues:'compañeros',documents:'documentos',train:'tren',retard:'retraso',solution:'solución'},pt:{pão:'pan',manhã:'mañana',padaria:'panadería',quente:'caliente',equipe:'equipo',ônibus:'autobús',chuva:'lluvia',metrô:'metro'},it:{frutta:'fruta',mercato:'mercado',mele:'manzanas',piedi:'pies',ufficio:'oficina',riunione:'reunión',biglietto:'billete',borsa:'bolso'},de:{früh:'temprano',park:'parque',blumen:'flores',tee:'té',zug:'tren',verspätung:'retraso',nachricht:'mensaje',regenschirm:'paraguas'},ru:{рано:'temprano',парк:'parque',цветы:'flores',чай:'té',вокзале:'estación',поезд:'tren',друга:'amigo',фильм:'película'},ja:{'朝':'mañana','公園':'parque','花':'flor','お茶':'té','駅':'estación','友達':'amistad/amigo','電車':'tren','字幕':'subtítulos','映画':'película'},ko:{'아침에':'por la mañana','공원에':'al parque','꽃을':'las flores','친구를':'a un amigo','커피를':'café','자막이':'subtítulos','드라마를':'drama'},zh:{'早上':'mañana','公园':'parque','朋友':'amigo','火车':'tren','字幕':'subtítulos','电影':'película','消息':'mensaje'}};
const read103Data=Object.fromEntries(Object.entries(read103Raw).map(([l,a])=>[l,a.map(([level,title,img,...lines])=>({level,title,img,lines:lines.map(s=>s.split('|'))}))]));
let reading103=null,challenge103=null,rate103=1,mode103='bilingual',a103=null,utter103=null,generation103=0;
function tokens103(t,l=L){if(window.Intl?.Segmenter&&['ja','zh'].includes(l))return [...new Intl.Segmenter(l,{granularity:'word'}).segment(t)].map(x=>x.segment);return t.match(/\s+|[^\s]+/g)||[]}
function learned103(){return S.read103??={done:{},twists:{}}}
function xpLearn103(id,ok,skill){record100(id,ok,skill)}
function readDoor103(){return '<section class="read103-entry" style="background-image:linear-gradient(100deg,#0a2134f5,#0a21348a),url(bg810.webp)"><div><span class="read103-tag">LECTURA + ESCUCHA</span><h2>Altair Stories</h2><p>Historias bilingües, voz y práctica · '+read103Data[L].length+' lecturas</p>'+b('Abrir biblioteca','readHub103()')+'</div></section>'+tile('Aa','Trabalenguas','Pronuncia · repite · escucha tu voz','twistHub103()')}
function readHub103(){let p=learned103();show(1,back('academy100()')+ey(names[L])+'<h1>Altair Stories</h1><p>Escucha una historia, toca palabras y comprueba lo entendido. Elige entre los MP3 incluidos y la voz de tu dispositivo en cada lectura. Al tocar una palabra escucharás su MP3 cuando esté disponible; también puedes guardar vocabulario.</p><div class="read103-grid">'+read103Data[L].map((x,i)=>'<button class="read103-card" onclick="openRead103('+i+')"><img loading="lazy" src="'+x.img+'" alt=""><span>'+x.level+' · '+(p.done[i]?'Repasar':'4 frases')+'</span><strong>'+safe(x.title)+'</strong></button>').join('')+'</div>'+b('Trabalenguas','twistHub103()','soft full'))}
function openRead103(i){let x=read103Data[L][i];reading103={i,line:0,whole:false};show(1,back('readHub103()')+ey(names[L]+' · '+x.level)+'<h1>'+safe(x.title)+'</h1><div class="read103-hero"><img src="'+x.img+'" alt="Paisaje de la historia"><div class="read103-wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div></div><div class="read103-controls"><button id="play103" onclick="playRead103()">▶ Reproducir</button><button class="soft" aria-label="Detener y volver al inicio" onclick="reset110()">■</button><button class="soft" onclick="rateRead103(this)">'+rate103+'×</button><button class="soft" onclick="modeRead103(this)">Bilingüe</button></div>'+voiceOptions110()+'<progress aria-label="Avance de la historia" id="progress103"  value="0" max="4"></progress><div id="lines103">'+x.lines.map(([t,v],j)=>'<section class="read103-line" id="line103-'+j+'"><div><button class="read103-sentence" aria-label="Reproducir frase '+(j+1)+'" onclick="lineRead103('+j+')">▶</button><div class="read103-words">'+tokens103(t).map((w,k)=>w.trim()&&/[\p{L}\p{N}]/u.test(w)?'<button class="read103-word" data-word="'+k+'" onclick="wordRead103('+j+','+k+')">'+safe(w)+'</button>':safe(w)).join('')+'</div></div><p class="read103-translation">'+safe(v)+'</p></section>').join('')+'</div><div id="word103" aria-live="polite"></div>'+b('Practicar comprensión','startReadQuiz103('+i+')')+'<p class="read103-note">Las frases se resaltan según el audio. El seguimiento de palabras del MP3 es aproximado; puedes tocar cada palabra para escucharla.</p>');mode103='bilingual';cleanup.push(stop103)}
function modeRead103(el){mode103=mode103==='bilingual'?'target':mode103==='target'?'listen':'bilingual';el.textContent={bilingual:'Bilingüe',target:'Solo idioma',listen:'Solo escucha'}[mode103];$('lines103').className='read103-'+mode103}
function rateRead103(el){rate103=rate103===1?.75:rate103===.75?1.2:1;el.textContent=rate103+'×';if(a103)a103.playbackRate=rate103}
function markLine103(j,k=-1){document.querySelectorAll('.read103-line').forEach((el,i)=>el.classList.toggle('active',i===j));document.querySelectorAll('.read103-word').forEach(el=>el.classList.remove('spoken'));let el=$('line103-'+j);if(el&&k>=0)el.querySelector('[data-word="'+k+'"]')?.classList.add('spoken');if($('progress103'))$('progress103').value=j;}
const cues110={"0": [0.0, 2.385, 6.835, 11.315, 15.3], "1": [0.0, 3.445, 7.705, 10.805, 15.2], "2": [0.0, 3.74, 6.115, 10.59, 16.0], "3": [0.0, 3.245, 5.1337, 9.7237, 12.9937], "4": [0.0, 3.81, 7.85, 12.33, 17.4], "5": [0.0, 4.175, 7.805, 11.515, 15.996], "6": [0.0, 4.81, 9.7989, 15.1285, 20.5638], "7": [0.0, 6.09, 10.2917, 14.6093, 19.8854], "8": [0.0, 3.595, 8.56, 13.87, 21.325], "9": [0.0, 6.055, 10.92, 14.655, 20.8], "10": [0.0, 4.6, 8.9302, 12.8797, 18.9126], "11": [0.0, 5.665, 9.9081, 14.7411, 20.0787], "12": [0.0, 3.34, 7.1566, 11.2115, 15.4175]};
let native110=false;
function phone110(){return D.narrator110?.[L]==='phone'}
function voiceOptions110(){
 return '<div class="narrator110"><label for="voice110">Voz de lectura</label><select id="voice110" onchange="selectVoice110(this.value)"><option value="book">'+(L==='en'?'Audiolibro · MP3':'MP3 incluidos')+'</option><option value="phone" '+(phone110()?'selected':'')+'>Voz del dispositivo</option></select></div><div id="info110" role="status"></div>'
}
function selectVoice110(value){
 reset110();D.narrator110??={};D.narrator110[L]=value;save();
 if($('info110'))$('info110').textContent=phone110()?'La voz disponible depende del idioma y del dispositivo.':''
}
function best110(tag,lang){
 const norm=s=>s.replace(/_/g,'-').toLowerCase(),score=v=>(norm(v.lang)===norm(tag)?12:0)+(/natural|premium|enhanced|neural|siri|mejorada|alta calidad/i.test(v.name)?9:0)+(v.default?1:0);
 return (window.speechSynthesis?.getVoices()||[]).filter(v=>norm(v.lang).split('-')[0]===lang).sort((a,b)=>score(b)-score(a))[0]
}
function label110(state){
 let b=$('play103');if(b)b.textContent=state==='playing'?'Ⅱ Pausar':state==='paused'?'▶ Continuar':'▶ Reproducir';
 document.querySelector('.read103-hero')?.classList.toggle('playing110',state==='playing')
}
function stop103(){
 generation103++;
 if(native110){window.Voice?.stop();native110=false}
 if(a103){a103.onended=a103.ontimeupdate=a103.onerror=null;a103.pause();a103=null}
 if(utter103){utter103.onend=utter103.onerror=null;window.speechSynthesis?.cancel();if(window.speechSynthesis?.paused)speechSynthesis.resume();utter103=null}
 label110('stop')
}
function reset110(){stop103();markLine103(0);if(reading103)reading103.line=0}
function voiceRead103(t,path,rate,lang,done,progress,fail){
 stop103();halt();const g=generation103,stamp=scene,active=()=>g===generation103&&stamp===scene;
 const end=()=>{if(active()){a103=null;utter103=null;label110('stop');done?.()}};
 const failMsg=()=>{if(active()){stop103();msg('No se pudo reproducir. Prueba otra voz o comprueba tu conexión.')}};
 let tried=false;
 const useDevice=()=>{
  if(!active())return;
  if(window.speechSynthesis&&window.SpeechSynthesisUtterance){
   let u=utter103=new SpeechSynthesisUtterance(t);u.lang=lang==='en'?(D.ca78?'en-CA':accent82()||'en-US'):(locales[lang]||lang);
   u.rate=rate;let v=best110(u.lang,lang);if(v)u.voice=v;
   u.onend=end;u.onerror=()=>{if(active()){utter103=null;if(path&&!tried)mp3();else failMsg()}};
   u.onboundary=e=>{if(active()&&progress)progress(e.charIndex/Math.max(1,t.length))};
   speechSynthesis.speak(u)
  }else if(window.Voice&&typeof installedWeb==='undefined'){native110=true;speak6(t,rate,lang);label110('stop')}
  else if(path&&!tried)mp3();else failMsg()
 };
 const mp3=()=>{
  tried=true;let a=a103=new Audio(path);a.preservesPitch=true;a.webkitPreservesPitch=true;a.playbackRate=rate;
  a.onended=end;a.ontimeupdate=()=>{if(active()&&a.duration&&progress)progress(a.currentTime/a.duration,a.currentTime)};
  const problem=()=>{if(!active()||a103!==a)return;a103=null;a.onerror=a.onended=a.ontimeupdate=null;
   if(fail)return fail();if(phone110())return failMsg();
   if($('info110'))$('info110').textContent='MP3 no disponible. Se usará la voz del dispositivo.';
   useDevice()
  };a.onerror=problem;a.play().catch(problem)
 };
 if(path&&!phone110())mp3();else useDevice()
}
function playRead103(){
 if(a103){
  if(!a103.paused){a103.pause();label110('paused')}
  else{let a=a103;label110('playing');a.play().catch(()=>{if(a===a103){stop103();msg('Pulsa reproducir para reintentar.')}})}
  return
 }
 if(utter103){if(speechSynthesis.paused){speechSynthesis.resume();label110('playing')}else{speechSynthesis.pause();label110('paused')}return}
 let r=reading103,c=cues110[r.i],x=read103Data[L][r.i];
 if(phone110()&&!window.speechSynthesis&&window.Voice&&typeof installedWeb==='undefined'){
  reset110();native110=true;speak6(x.lines.map(v=>v[0]).join(' '),rate103,L);
  $('info110').textContent='Voz del dispositivo sin seguimiento. Pulsa ■ para detener.';return
 }
 if(L!=='en'||phone110()||!c||[12].includes(r.i))return lineRead103(0,true);
 r.line=0;r.whole=true;markLine103(0);
 voiceRead103(x.lines.map(v=>v[0]).join(' '),'read103/book110-'+r.i+'.mp3',rate103,'en',()=>{
  markLine103(3);$('progress103').value=4
 },(p,time)=>{
  let j=0;while(j<3&&time>=c[j+1])j++;r.line=j;
  spoken110(j,x.lines[j][0],(time-c[j])/(c[j+1]-c[j]))
 },()=>lineRead103(0,true));label110('playing')
}
function spoken110(j,t,f){
 f=Math.min(.999,Math.max(0,f));
 let ids=tokens103(t).map((w,k)=>w.trim()?k:-1).filter(k=>k>=0);
 markLine103(j,ids[Math.floor(f*ids.length)]);$('progress103').value=j+f
}
function lineRead103(j,whole=false){
 let r=reading103,x=read103Data[L][r.i],t=x.lines[j][0];r.line=j;r.whole=whole;markLine103(j);
 voiceRead103(t,pathRead103(r.i,j),rate103,L,()=>{
  if(whole&&j+1<x.lines.length)lineRead103(j+1,true);
  else{markLine103(j);$('progress103').value=j+1}
 },f=>spoken110(j,t,f));if(a103||utter103)label110('playing')
}

function pathRead103(i,j){return 'read103/'+L+'-r'+i+'-'+j+'.mp3'+(location.protocol==='https:'?'?v=110':'')}
function wordRead103(j,k){let x=read103Data[L][reading103.i],w=tokens103(x.lines[j][0])[k],key=w.toLowerCase().replace(/[^\p{L}\p{N}]/gu,''),meaning=read103Gloss[L]?.[key];$('word103').innerHTML='<section class="read103-pop"><strong>'+safe(w)+'</strong><p>'+safe(meaning||'Traducción en contexto: '+x.lines[j][1])+'</p>'+b('Guardar en cuaderno','saveWord103('+j+','+k+')','soft')+b('Cerrar','document.getElementById(\'word103\').innerHTML=\'\'','soft')+'</section>';let file=read103WordAudio[L]?.[key];voiceRead103(key||w,file?'read103/'+file+'.mp3':null,1,L);}
function saveWord103(j,k){let x=read103Data[L][reading103.i],w=tokens103(x.lines[j][0])[k],key=w.toLowerCase().replace(/[^\p{L}\p{N}]/gu,''),m=read103Gloss[L]?.[key]||'Frase: '+x.lines[j][1];let z=log100();if(!z.notes.some(n=>n[0]===w&&n[1]===m))z.notes.push([w,m]);save();msg('Guardado en tu cuaderno')}
function startReadQuiz103(i){let x=read103Data[L][i];challenge103={i,p:0,h:0,order:mix(x.lines.map((_,j)=>j)).concat(mix(x.lines.map((_,j)=>j)),mix(x.lines.map((_,j)=>j))),answered:false};drawReadQuiz103()}
function drawReadQuiz103(){let s=challenge103,x=read103Data[L][s.i];if(s.p===s.order.length){if(s.h>=9)learned103().done[s.i]=true;save();return show(1,back('readHub103()')+'<h1>Lectura terminada</h1>'+box('<h2>'+s.h+' / '+s.order.length+'</h2><p>'+Math.round(s.h/s.order.length*100)+'% de comprensión en esta ronda. El XP se gana por respuestas verificadas; los repasos posteriores consolidan el dominio.</p>'+b('Repetir lectura','openRead103('+s.i+')')+b('Biblioteca','readHub103()','soft full')))}let j=s.order[s.p],listen=s.p>=4,dict=s.p>=8,t=x.lines[j][0],opts=mix(x.lines.map(y=>y[1]));s.answered=false;s.opts=opts;show(1,back('readHub103()')+ey('Comprensión · '+(s.p+1)+' / '+s.order.length)+track(s.p,s.order.length)+box('<h2>'+(dict?'Dictado: escribe lo que escuchas':listen?'Escucha y selecciona el significado':'¿Qué significa esta frase?')+'</h2>'+(!listen?'<h3>'+safe(t)+'</h3>':'')+b('▶ Escuchar','readQuizAudio103()','soft full')+'<div id="answers103">'+(dict?'<textarea id="dict103" rows="3" autocomplete="off" placeholder="Escribe la frase"></textarea>'+b('Corregir','gradeDict103()'):opts.map((v,k)=>b(safe(v),'gradeRead103('+k+')','soft full')).join(''))+'</div>'));cleanup.push(stop103)}
function readQuizAudio103(){let s=challenge103,j=s.order[s.p];voiceRead103(read103Data[L][s.i].lines[j][0],pathRead103(s.i,j),rate103,L)}
function gradeRead103(k){let s=challenge103;if(s.answered)return;s.answered=true;let j=s.order[s.p],x=read103Data[L][s.i],r=x.lines[j],ok=s.opts[k]===r[1];s.h+=+ok;xpLearn103('read103-'+s.i+'-'+(s.p>=4?'listen':'read')+'-'+j,ok,s.p>=4?'Escucha':'Lectura');stop103();let vocab=tokens103(r[0]).map(w=>[w,read103Gloss[L]?.[w.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'')]]).filter(a=>a[1]);$('answers103').innerHTML='<div class="read103-feedback"><h3>'+(ok?'✓ ¡Correcto!':'Vamos a corregirlo')+'</h3>'+(!ok?'<p>Elegiste: '+safe(s.opts[k])+'</p>':'')+'<p><strong>'+safe(r[0])+'</strong></p><p>Significado: '+safe(r[1])+'</p>'+(vocab.length?'<p>'+vocab.map(([w,m])=>safe(w)+' = '+safe(m)).join(' · ')+'</p>':'')+'<p><strong>Gramática:</strong> '+safe(grammarRead103(r[0],L))+'</p><p>'+(!ok?'Tu opción corresponde a otra frase de la historia. Escucha la oración completa y compárala con el significado correcto antes de continuar.':'Relacionaste el mensaje con su significado. Intenta decirlo sin mirar la traducción.')+'</p>'+b('▶ Repetir frase','readQuizAudio103()','soft full')+b('Siguiente','challenge103.p++;drawReadQuiz103()')+'</div>'}
function grammarRead103(t,l){if(l==='en'){let rules=[[/^Had I/i,'Had I + participio es una inversión condicional formal: equivale a If I had + participio. Would have + participio describe un resultado hipotético pasado.'],[/could have/i,'Could have + participio habla de una posibilidad pasada que no necesariamente ocurrió.'],[/although|while I see/i,'Although/while introducen una concesión: la oración principal presenta el resultado a pesar de esa circunstancia.'],[/despite/i,'Despite va antes de un sustantivo o gerundio; no se usa despite of.'],[/instead of|rather than/i,'Instead of/rather than contrastan dos opciones; después de instead of se usa sustantivo o verbo en -ing.'],[/until/i,'Until significa hasta que y marca el límite temporal de una acción.'],[/as soon as/i,'As soon as significa en cuanto. Para hablar del futuro en esa subordinada suele usarse presente simple.'],[/the more/i,'The more…, the more… expresa que dos cambios aumentan juntos.'],[/before/i,'Before indica anterioridad. Antes de un verbo sin sujeto explícito se puede usar la forma -ing.'],[/\bbut\b/i,'But introduce un contraste. Identifica las dos oraciones y la diferencia que establece entre ellas.'],[/because/i,'Because introduce la razón. La cláusula que sigue explica por qué ocurre la acción principal.'],[/^there is/i,'There is + sustantivo singular expresa existencia; con plural se usa there are.'],[/had improved/i,'Had + participio es past perfect: una acción anterior a otro momento pasado.'],[/will |might /i,'Will/might + verbo base expresa futuro o posibilidad; no añadas to después del modal.'],[/^I |^We |^They /i,'En inglés el sujeto normalmente se expresa. Identifica el sujeto, el verbo y su complemento antes de traducir palabra por palabra.']];return rules.find(([p])=>p.test(t))?.[1]||'Busca primero el verbo principal y su sujeto; después identifica los complementos que añaden contexto.'}return {fr:'Observa el sujeto y el verbo conjugado. Los artículos y las preposiciones pueden contraerse (au, du). Cuando aparece bien que, revisa el subjuntivo.',pt:'Observa las terminaciones del verbo y la concordancia de género y número. Embora introduce concesión y suele exigir subjuntivo.',it:'Las terminaciones verbales indican persona y tiempo; el pronombre sujeto suele omitirse cuando es evidente. Nonostante introduce una concesión.',ja:'Las partículas marcan función: は tema, を objeto, に destino o tiempo, で lugar de acción. El verbo suele ir al final.',ko:'Las partículas 은/는 marcan tema, 이/가 sujeto, 을/를 objeto. Las terminaciones 요 hacen cortés el estilo; el verbo suele cerrar la oración.',zh:'El orden habitual es sujeto + verbo + objeto. Los marcadores de tiempo y aspecto aportan información; no se conjuga el verbo por persona.',de:'En una oración principal declarativa el verbo conjugado suele estar en segunda posición. Con obwohl, el verbo conjugado va al final de la subordinada.',ru:'El caso de los sustantivos depende de su función y de la preposición. Identifica el verbo, su sujeto y los complementos antes de traducir.'}[l]||'Identifica el verbo y los complementos.'}
function normalizeDict103(t){return t.normalize('NFC').toLocaleLowerCase().replace(/[\p{P}\p{S}]/gu,' ').replace(/\s+/g,' ').trim()}
function gradeDict103(){let s=challenge103;if(s.answered)return;let t=$('dict103').value.trim();if(!t)return msg('Escribe lo que escuchaste');s.answered=true;let j=s.order[s.p],r=read103Data[L][s.i].lines[j],hit=normalizeDict103(t)===normalizeDict103(r[0]);s.h+=+hit;xpLearn103('read103-'+s.i+'-dict-'+j,hit,'Escritura');stop103();$('answers103').innerHTML='<div class="read103-feedback"><h3>'+(hit?'✓ Dictado correcto':'Compara tu dictado')+'</h3><p>Tu respuesta: '+safe(t)+'</p><p><strong>Modelo:</strong> '+safe(r[0])+'</p><p>'+safe(r[1])+'</p><p><strong>Gramática:</strong> '+safe(grammarRead103(r[0],L))+'</p>'+(!hit?diff82(t,r[0],L)+'<p>Compara las palabras que faltan o cambian. Escucha a 0.75× y repite la frase en voz alta. Se evalúa la frase de referencia, no otras traducciones válidas.</p>':'')+b('▶ Oír modelo','readQuizAudio103()','soft full')+b('Siguiente','challenge103.p++;drawReadQuiz103()')+'</div>'}
function twistHub103(){show(1,back('academy100()')+ey(names[L])+'<h1>Trabalenguas</h1><p>Empieza despacio, avanza a velocidad normal y grábate para comparar tu ritmo y articulación.</p>'+twist103Raw[L].map(([t,v],i)=>tile('♪',safe(t),safe(v),'openTwist103('+i+')')).join(''))}
function openTwist103(i){let [t,v,why]=twist103Raw[L][i];show(1,back('twistHub103()')+ey(names[L]+' · Pronunciación')+'<h1>'+safe(t)+'</h1>'+box('<p>'+safe(v)+'</p><h3>Qué practicar</h3><p>'+safe(why)+'</p><div class="line">'+b('0.65×','twistVoice103('+i+',.65)','soft')+b('1×','twistVoice103('+i+',1)','soft')+b('1.15×','twistVoice103('+i+',1.15)','soft')+'</div>'+b('■ Detener','stop103()','soft full'))+box('<h3>Tu voz</h3><p>Graba y escucha tu intento. No se asigna una puntuación automática sin reconocimiento fiable.</p>'+b('Grabar / detener','recordTwist103()')+'<p id="twistStatus103" role="status"></p><audio id="twistTake103" controls hidden></audio>')+box('<h3>Recuerdo activo</h3><p>¿Cuál es el significado?</p><div id="twistAnswer103">'+mix(twist103Raw[L].map(x=>x[1])).slice(0,3).filter(a=>a!==v).concat(v).sort((a,b)=>a.localeCompare(b)).map(t=>b(safe(t),'gradeTwist103('+i+','+twist103Raw[L].findIndex(x=>x[1]===t)+')','soft full')).join('')+'</div>'));cleanup.push(stop103)}
function twistVoice103(i,r){voiceRead103(twist103Raw[L][i][0],'read103/'+L+'-t'+i+'.mp3',r,L)}
let twistRecorder103=null;
function recordTwist103(){return startMic105('twist')}
function gradeTwist103(i,j){let hit=i===j;xpLearn103('twist103-'+i,hit,'Vocabulario');if(hit)learned103().twists[i]=true;save();$('twistAnswer103').innerHTML='<h3>'+(hit?'✓ Correcto':'Respuesta correcta')+'</h3><p>'+safe(twist103Raw[L][i][1])+'</p><p>'+safe(twist103Raw[L][i][2])+'</p>'+b('Siguiente trabalenguas','openTwist103('+((i+1)%twist103Raw[L].length)+')')}
