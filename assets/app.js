(() => {
  const MONTHS = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.'];
  // วันนี้ตามเวลากรุงเทพฯ เพื่อซ่อนรอบที่ผ่านไปแล้ว
  const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bangkok' }).format(new Date());
  const upcoming = el => el.dataset.dates.split(' ').filter(d => d >= today);
  // NFKD ทำให้สระอำพิมพ์แบบไหนก็ค้นเจอ และตัดเครื่องหมายบนอักษรละติน (ü เป็น u)
  const norm = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
  const byDate = (a, b) => a.key.localeCompare(b.key);
  const paint = (el, iso) => {
    const box = el.querySelector('[data-next]');
    if (!box || !iso) return;
    box.querySelector('.day').textContent = +iso.slice(8);
    box.querySelector('.mon').textContent = MONTHS[+iso.slice(5, 7) - 1];
  };

  // การ์ดทุกหน้า: ซ่อนงานที่จบแล้ว และแสดงวันรอบถัดไป
  const allCards = [...document.querySelectorAll('.card[data-event]')];
  allCards.forEach(c => {
    const next = upcoming(c);
    c.hidden = !next.length;
    paint(c, next[0]);
  });

  // ตัวเลือกเดือน: เหลือเฉพาะเดือนที่ยังมีรอบข้างหน้า
  const openMonths = new Set(allCards.flatMap(upcoming).map(d => d.slice(0, 7)));
  document.querySelectorAll('select[name=month]').forEach(s => {
    [...s.options].forEach(o => { if (o.value && !openMonths.has(o.value)) o.remove(); });
  });

  // หน้าแรก: แสดงเฉพาะรายการใกล้ถึงตามจำนวนที่กำหนด
  document.querySelectorAll('.grid[data-limit]').forEach(grid => {
    const rows = [...grid.children].map(c => ({ c, key: upcoming(c)[0] || '9' })).sort(byDate);
    rows.forEach(({ c, key }, i) => { c.hidden = key === '9' || i >= +grid.dataset.limit; grid.append(c); });
    const empty = document.getElementById('soon-none');
    if (empty) empty.hidden = rows.some(({ c }) => !c.hidden);
  });

  const form = document.getElementById('filters');
  if (form) {
    const { month, q, free } = form.elements;
    const list = document.getElementById('list');
    const cards = [...list.children].map(c => ({ c, text: norm(c.dataset.text) }));
    const chips = [...form.querySelectorAll('[data-cat]')];
    const params = new URLSearchParams(location.search);
    let cat = chips.some(b => b.dataset.cat === params.get('cat')) ? params.get('cat') : '';
    if ([...month.options].some(o => o.value === params.get('month'))) month.value = params.get('month');
    q.value = params.get('q') || '';
    free.checked = params.get('free') === '1';

    const saveUrl = () => {
      const p = new URLSearchParams();
      if (cat) p.set('cat', cat);
      if (month.value) p.set('month', month.value);
      if (q.value.trim()) p.set('q', q.value.trim());
      if (free.checked) p.set('free', '1');
      const qs = p.toString();
      // บางเบราว์เซอร์ไม่ให้แก้ URL เมื่อเปิดไฟล์ตรงจากเครื่อง
      try { history.replaceState(null, '', location.pathname + (qs ? `?${qs}` : '') + location.hash); } catch {}
    };
    const apply = () => {
      const terms = norm(q.value).split(/\s+/).filter(Boolean);
      let n = 0;
      cards.map(({ c, text }) => {
        const next = upcoming(c).filter(d => d.startsWith(month.value));
        c.hidden = !(next.length && (!cat || c.dataset.cat === cat) && (!free.checked || c.dataset.free === '1') && terms.every(t => text.includes(t)));
        if (!c.hidden) { n++; paint(c, next[0]); }
        return { c, key: next[0] || '9' };
      }).sort(byDate).forEach(({ c }) => list.append(c));
      chips.forEach(b => b.setAttribute('aria-pressed', b.dataset.cat === cat));
      document.getElementById('count').textContent = `${n} กิจกรรม`;
      document.getElementById('none').hidden = n > 0;
      saveUrl();
    };
    chips.forEach(b => b.addEventListener('click', () => { cat = b.dataset.cat; apply(); }));
    month.addEventListener('change', apply);
    free.addEventListener('change', apply);
    q.addEventListener('input', apply);
    form.addEventListener('submit', e => { e.preventDefault(); apply(); });
    document.getElementById('reset').addEventListener('click', () => {
      cat = ''; month.value = ''; q.value = ''; free.checked = false;
      apply();
      q.focus();
    });
    apply();
  }

  const event = document.querySelector('.event[data-event]');
  if (event) {
    event.querySelector('.past').hidden = upcoming(event).length > 0;
    const related = event.querySelector('.related');
    if (related) related.hidden = ![...related.querySelectorAll('.card')].some(c => !c.hidden);
  }
})();
