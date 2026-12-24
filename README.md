# HomJai (ห่มใจ): ชุดเนื้อหาเว็บไซต์

| ไฟล์ | ใช้ทำอะไร |
|---|---|
| [content/01-home.md](content/01-home.md) | หน้าแรก |
| [content/02-events.md](content/02-events.md) | กิจกรรม 15 รายการ ม.ค.–มี.ค. 2570 |
| [content/03-news.md](content/03-news.md) | ข่าวกิจกรรมและบทความ |
| [content/05-how-to-book.md](content/05-how-to-book.md) | วิธีจองและคำถามที่พบบ่อย |
| [about.md/about.md](about.md/about.md) | เกี่ยวกับเรา |
| [data/events.json](data/events.json) | ข้อมูลกิจกรรมสำหรับสร้างเว็บ |
| [index.html](index.html) | **หน้าเว็บ ดับเบิลคลิกเพื่อเปิด** |
| [tools/build.py](tools/build.py) | สร้างหน้าเว็บใหม่หลังแก้ข้อมูล: `python3 tools/build.py` |
| [Image/](Image/) | โลโก้ แบนเนอร์ ภาพหมวด และปฏิทิน |

ข้อมูลกิจกรรมตรวจเมื่อ 24 ธันวาคม 2569 ให้ตรวจราคาและที่ว่างอีกครั้งก่อนเผยแพร่

หน้าเว็บอ่านข้อมูลจาก `data/events.json`, `content/03-news.md`, `content/05-how-to-book.md` และ `about.md/about.md` ส่วนหน้าแรกและไฟล์ Markdown อื่นไม่ได้เชื่อมอัตโนมัติ

## เว็บที่เผยแพร่

<https://homjai.vercel.app> (Vercel, ทีม Genpharma) อัปเดตเองทุกครั้งที่ push ขึ้น branch `main` ให้รัน `python3 tools/build.py` ก่อน commit เสมอ

สีและฟอนต์แก้ที่ `assets/brand.css`

เอกสารภายใน (แผนธุรกิจ โปรโมชั่น งานวิจัย แผนดีไซน์) เก็บในเครื่องของทีม ไม่อยู่ใน repo นี้
