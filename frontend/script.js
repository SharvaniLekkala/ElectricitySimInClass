(function(){
	const API_BASE = 'http://127.0.0.1:8000';

	// Elements
	const classForm = document.getElementById('class-form');
	const classIdInput = document.getElementById('class-id');
	const classNameInput = document.getElementById('class-name');
	const classDescInput = document.getElementById('class-desc');
	const schedulesList = document.getElementById('schedules-list');
	const addScheduleBtn = document.getElementById('add-schedule');
	const resetFormBtn = document.getElementById('reset-form');
	const classesUl = document.getElementById('classes');

	const simClassSelect = document.getElementById('sim-class');
	const simDtInput = document.getElementById('sim-dt');
	const runSimBtn = document.getElementById('run-sim');
	const simStatus = document.getElementById('sim-status');

	const dayOptions = [
		{ v: 0, t: 'Mon' },
		{ v: 1, t: 'Tue' },
		{ v: 2, t: 'Wed' },
		{ v: 3, t: 'Thu' },
		{ v: 4, t: 'Fri' },
		{ v: 5, t: 'Sat' },
		{ v: 6, t: 'Sun' },
	];

	function pad2(n){ return n.toString().padStart(2,'0'); }

	function toLocalISOString(dtStr){
		// Return the datetime-local string as-is (no timezone suffix)
		// Example: 2025-09-08T09:08
		return dtStr || null;
	}

	function createScheduleRow(initial){
		const row = document.createElement('div'); row.className='row';
		const daySel = document.createElement('select');
		dayOptions.forEach(d=>{ const o=document.createElement('option'); o.value=d.v; o.textContent=d.t; daySel.appendChild(o); });
		const startInput = document.createElement('input'); startInput.type='time'; startInput.required=true;
		const endInput = document.createElement('input'); endInput.type='time'; endInput.required=true;
		const removeBtn = document.createElement('button'); removeBtn.type='button'; removeBtn.textContent='Remove'; removeBtn.addEventListener('click',()=>row.remove());
		if(initial){ daySel.value=String(initial.day_of_week); startInput.value=initial.start_time?.slice(0,5)||''; endInput.value=initial.end_time?.slice(0,5)||''; }
		row.appendChild(daySel); row.appendChild(startInput); row.appendChild(endInput); row.appendChild(removeBtn);
		return row;
	}

	function resetForm(){ classIdInput.value=''; classNameInput.value=''; classDescInput.value=''; schedulesList.innerHTML=''; }

	function collectSchedules(){
		const spans=[]; schedulesList.querySelectorAll('.row').forEach(r=>{
			const [daySel,startInput,endInput] = r.querySelectorAll('select, input');
			if(!startInput.value || !endInput.value) return;
			if(endInput.value <= startInput.value) throw new Error('Each schedule must have end > start.');
			spans.push({ day_of_week:Number(daySel.value), start_time:startInput.value+':00', end_time:endInput.value+':00' });
		});
		return spans;
	}

	async function fetchJSON(url, options){
		const res = await fetch(url, { ...options, headers: { 'Content-Type':'application/json', ...(options?.headers||{}) } });
		if(!res.ok){ let detail=''; try{ const j=await res.json(); detail=j.detail||JSON.stringify(j);}catch{}; throw new Error(`HTTP ${res.status} ${res.statusText} ${detail}`); }
		return res.status===204? null : res.json();
	}

	function renderClasses(list){
		classesUl.innerHTML='';
		list.forEach(cls=>{
			const li = document.createElement('li');
			const left = document.createElement('div'); const right = document.createElement('div');
			const title = document.createElement('div'); title.textContent = cls.name;
			const desc = document.createElement('div'); desc.textContent = cls.description || '';
			const schedWrap = document.createElement('div'); (cls.schedules||[]).forEach(s=>{ const b=document.createElement('span'); b.className='badge'; b.textContent=`${dayOptions[s.day_of_week].t} ${s.start_time.slice(0,5)}-${s.end_time.slice(0,5)}`; schedWrap.appendChild(b); });
			left.appendChild(title); left.appendChild(desc); left.appendChild(schedWrap);
			const editBtn = document.createElement('button'); editBtn.textContent='Edit'; editBtn.addEventListener('click', ()=>{ classIdInput.value=cls.id; classNameInput.value=cls.name; classDescInput.value=cls.description||''; schedulesList.innerHTML=''; (cls.schedules||[]).forEach(s=>schedulesList.appendChild(createScheduleRow(s))); window.scrollTo({top:0,behavior:'smooth'}); });
			const delBtn = document.createElement('button'); delBtn.textContent='Delete'; delBtn.addEventListener('click', async()=>{ if(!confirm('Delete this class?')) return; await fetchJSON(`${API_BASE}/classes/${cls.id}`, { method:'DELETE' }); await refreshAll(); });
			right.appendChild(editBtn); right.appendChild(delBtn);
			li.appendChild(left); li.appendChild(right); classesUl.appendChild(li);
		});
	}
	function renderSimClasses(list){ simClassSelect.innerHTML=''; list.forEach(cls=>{ const o=document.createElement('option'); o.value=cls.id; o.textContent=cls.name; simClassSelect.appendChild(o); }); }

	async function refreshAll(){ const classes = await fetchJSON(`${API_BASE}/classes`); renderClasses(classes); renderSimClasses(classes); }

	addScheduleBtn.addEventListener('click', ()=> schedulesList.appendChild(createScheduleRow()));
	resetFormBtn.addEventListener('click', (e)=>{ e.preventDefault(); resetForm(); });
	classForm.addEventListener('submit', async (e)=>{
		e.preventDefault();
		const name=classNameInput.value.trim(); if(!name){ alert('Name is required'); return; }
		let schedules; try{ schedules=collectSchedules(); }catch(err){ alert(err.message); return; }
		const payload = { name, description: classDescInput.value.trim()||null, schedules };
		try{
			const id = classIdInput.value.trim();
			if(id){ await fetchJSON(`${API_BASE}/classes/${id}`, { method:'PUT', body: JSON.stringify(payload) }); }
			else { await fetchJSON(`${API_BASE}/classes`, { method:'POST', body: JSON.stringify(payload) }); }
			resetForm(); await refreshAll();
		}catch(err){ alert(err.message); }
	});

	function setDefaultSimTime(){ const now=new Date(); simDtInput.value = `${now.getFullYear()}-${pad2(now.getMonth()+1)}-${pad2(now.getDate())}T${pad2(now.getHours())}:${pad2(now.getMinutes())}`; }
	async function runSimulation(){ const clsId=simClassSelect.value; if(!clsId){ simStatus.textContent='Power: -'; simStatus.className='status'; return; } const localIso = toLocalISOString(simDtInput.value); try{ const q=new URLSearchParams({ class_id:String(clsId) }); if(localIso) q.set('timestamp', localIso); const res=await fetchJSON(`${API_BASE}/power_state?${q}`); const on=!!res.is_power_on; simStatus.textContent=`Power: ${on?'ON':'OFF'}`; simStatus.className=`status ${on?'on':'off'}`; }catch(err){ alert(err.message); }}
	runSimBtn.addEventListener('click', runSimulation);
	simClassSelect.addEventListener('change', runSimulation);
	simDtInput.addEventListener('change', runSimulation);

	setDefaultSimTime(); refreshAll().then(runSimulation).catch(console.error);
})();
