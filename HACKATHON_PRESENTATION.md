
# MediTrack — Medicine Reminder & Adherence App

### Hackathon Presentation Document

**Team Name:** MediTrack Team
**Track:** Healthcare / Health-Tech
**Date:** June 2026

---

## 🎤 Opening — Why We Built This

Namaste everyone! Hum MediTrack team se hain aur aaj hum aapko ek aisa project dikhana chahte hain jo humne ek bahut hi personal experience se inspire hokar banaya hai.

Humme se sabke ghar mein koi na koi aisa hoga — chahe dada-dadi ho, parents ho, ya koi family member — jo regularly medicines lete hain. Aur kitni baar hota hai ki wo apni dawai lena bhool jaate hain, ya timing galat ho jaati hai, ya "aaj theek lag raha hai toh aaj chhod deta hoon" sochte hain.

Yeh sirf hamare ghar ki problem nahi hai. **WHO ke data ke according, chronic diseases wale 50% patients apni medicines sahi se nahi lete.** Sirf America mein hi isse har saal 1,25,000 preventable deaths hoti hain aur healthcare system ko lagbhag $300 billion ka nuksaan hota hai.

Toh humne socha — kya hum ek simple, sunder aur kaam ki app bana sakte hain jo yeh problem solve kare?

**Answer: Haan — aur uska naam hai MediTrack.**

---

## 🧩 The Problem — In Detail

Humne research kiya ki log medicines kyu miss karte hain, aur kuch common patterns nikle:

| # | Problem | Real-Life Example |
|---|---------|-------------------|
| 1 | **Bhool jaate hain** | Subah ki bhag-daur mein dawai yaad hi nahi aati |
| 2 | **Schedule confusing hota hai** | 3-4 alag medicines, alag timing — sab mix ho jaata hai |
| 3 | **Progress nahi dikhta** | Fitness app mein steps dikhte hain, par medicines ka koi tracker nahi |
| 4 | **Phone alarm kaafi nahi** | Alarm baja, dismiss kiya, aur bhool gaye |
| 5 | **Motivation nahi milti** | Bina feedback ke habit banana mushkil hai |

**Hum in sab problems ko ek jagah solve karna chahte the — aur yehi MediTrack ka idea hai.**

---

## 💡 Our Solution — MediTrack

MediTrack ek **mobile-first web application** hai jo medicine reminder se bahut aage jaati hai.

### Bas Reminder Nahi — Pura System

| Regular Reminder App | MediTrack |
|---|---|
| Sirf alarm bajata hai | Smart notification — Take / Snooze / Skip buttons ke saath |
| Koi history nahi | Har dose track hoti hai — kab li, kab miss ki, timestamps ke saath |
| Sirf desktop pe kaam | Mobile-first design, phone pe install bhi hoti hai (PWA) |
| Bas itna hi | Water tracker, emergency contacts, health tips, dark mode — sab hai |
| Internet zaroori | Offline bhi kaam karti hai Service Worker ki wajah se |

**Ek line mein: Sirf yaad dilana nahi — habit banana, progress dikhana, aur motivated rakhna.**

---

## ✨ Key Features — Demo Walkthrough

### 1. 🔐 Authentication System
- Sign Up, Login, Forgot Password — pura flow hai
- Firebase Authentication (production) ya Demo Mode (hackathon ke liye)
- Demo Mode mein judges ko kuch bhi setup nahi karna — bas account banao aur shuru

### 2. 📊 Smart Dashboard
Yeh app ka main screen hai. Isme dikhta hai:
- **Time-based greeting** — "Good Morning, Rahul!" (chhoti si cheez, par feel acchi aati hai)
- **Aaj ki medicines** — kaun si leni hai, kaun si li, kaun si pending
- **Quick stats** — total medicines, aaj kitni li, kitni baaki
- **Weekly adherence ring** — ek glance mein consistency dikhe
- **Smart insights** — jaise "You tend to miss evening doses"
- **Streak counter** — motivation ke liye, jaise Snapchat streaks 😄

### 3. 💊 Medicine Management (Full CRUD)
- Medicine ka naam (40+ common medicines ka autocomplete)
- Dosage aur type (tablet, capsule, syrup, injection)
- Frequency (once/twice/thrice daily ya custom)
- Multiple reminder times set kar sakte hain
- Start aur end date
- Status — active, paused, completed
- Doctor ki instructions ke liye notes

### 4. 🔔 Intelligent Reminder System ← (Core Feature)
Yeh humari app ka dil hai:
- Jab dawai ka time hota hai → **browser push notification** aati hai
- Notification mein **3 buttons**: Take ✅ | Snooze 😴 | Skip ❌
- Snooze karne pe **10 minute baad phir yaad dilata hai**
- Har action log hoti hai — kya kiya, kab kiya
- Agar app khuli hai toh **in-app modal** bhi dikhta hai

### 5. 📈 Adherence Reports (Chart.js)
- **Weekly view** — bar chart: daily taken vs skipped
- **Monthly view** — 30-day trend line
- Kaun si medicine sabse zyada miss hoti hai
- Day-of-week analysis (weekend pe zyada miss hota hai!)
- Overall adherence percentage

### 6. 📜 History Log
- Puri medicine history — date filter ke saath
- Taken / Skipped / All filter
- Har entry mein timestamp — proper audit trail

### 7. 🌟 Extra Features
- **💧 Water Tracker** — daily 8 glass ka goal, simple glass counter
- **🆘 Emergency Contacts** — ek tap mein call karo
- **💡 Health Tips** — 30 tips jo daily rotate hote hain (din mein 3)
- **🌙 Dark Mode** — har jagah se toggle karo, preference yaad rakhta hai

---

## 🏗️ Technical Architecture

Humne architecture simple aur clean rakhi hai:

```
┌─────────────────────────────────────────────────┐
│          FRONTEND (Browser / PWA)                │
│   11 HTML Templates + 5 CSS Files + 9 JS Files  │
├─────────────────────────────────────────────────┤
│          ROUTES (Flask Blueprints × 5)           │
│   auth · medicine · reminder · history · extras  │
├─────────────────────────────────────────────────┤
│          SERVICES (Business Logic × 4)           │
│   auth · medicine · reminder · adherence         │
├─────────────────────────────────────────────────┤
│          DATABASE LAYER                          │
│   Firebase Firestore (prod) ↔ In-Memory (demo)  │
└─────────────────────────────────────────────────┘
```

### 🔑 Important Design Decision: Dual-Mode Data Layer

Yeh humari sabse smart decision thi:
- Har service function ek `DEMO_MODE` flag check karta hai
- `True` → data Python dictionaries mein jaata hai (in-memory)
- `False` → data Firebase Firestore mein jaata hai
- **Iska matlab:** Bina kisi Firebase setup ke puri app demo ho sakti hai
- Production mein jaana ho toh bas **ek config variable** change karo

**Judges ke liye:** Aap abhi baith ke try kar sakte ho — koi Firebase setup ki zaroorat nahi! 🎉

---

## 🛠️ Tech Stack

### Backend

| Technology | Version | Kyun Use Kiya |
|-----------|---------|--------------|
| **Python** | 3.8+ | Team ko acche se aata hai |
| **Flask** | 3.1.1 | Simple hai, raaste se hat jaata hai, is scale ke liye perfect |
| **Firebase Admin SDK** | 6.6.0 | Firestore aur Auth server-side handle karta hai |
| **python-dotenv** | 1.1.0 | API keys code se bahar rakhta hai |
| **Requests** | 2.32.3 | Firebase Auth REST API ke liye |
| **Gunicorn** | 23.0.0 | Production deployment ke liye |

### Frontend

| Technology | Kyun Use Kiya |
|-----------|--------------|
| **HTML5 + Jinja2** | Server-rendered templates — fast load, SEO friendly |
| **Vanilla CSS3** | Custom design system, CSS variables se theming |
| **Vanilla JavaScript** | No build step needed, simple aur fast |
| **Chart.js 4** | Beautiful charts bina zyada code ke |
| **Lucide Icons** | Clean, consistent icons |

### "React ya Next.js kyun nahi?"

Humne socha tha, par hackathon mein webpack configs aur state management se ladne mein time waste nahi karna tha. Vanilla JS modular files ke saath fast develop hua aur app ko client-side routing ya complex state ki zaroorat nahi. **9 JS modules bina kisi framework overhead ke smooth chal rahe hain.**

### "Firebase kyun? SQL database kyun nahi?"

- Server setup ki zaroorat nahi
- Built-in authentication
- Real-time capabilities (future ke liye)
- Free tier hackathon ke liye kaafi hai

---

## 📱 Progressive Web App (PWA)

MediTrack ek PWA hai, matlab:
- Phone ke **home screen pe install** ho sakti hai
- **Service Worker** static assets cache karta hai — offline bhi kaam karti hai
- **Push notifications** tab band hone pe bhi aati hain
- **Standalone mode** mein khulti hai — native app jaisi feel

### Caching Strategy:
- **Pages** → Network first, offline hone pe cache se
- **Static files** (CSS, JS) → Cache karo, background mein update karo
- **API calls** → Hamesha network se (fresh data chahiye)

---

## 🎨 UI/UX Design Philosophy

### Design Choices:

- **Color Palette:** Teal aur green — calming, medical feel, par boring nahi
- **Accent Color:** Amber — pending reminders aur warnings ke liye
- **Glassmorphism Cards:** Frosted-glass effect — modern aur layered feel
- **Dark Mode:** CSS variables se — koi bhi color hardcode nahi, toggle karo toh sab change ho
- **Skeleton Loaders:** Data load hone tak animated placeholders — app fast feel hoti hai
- **Floating Action Button:** Desktop pe "+" button — quickly medicine add karo

### Responsive Breakpoints:
| Screen Size | Layout |
|-------------|--------|
| < 640px | Phone — bottom nav, single column |
| 640px – 1024px | Tablet — 2 columns, collapsible sidebar |
| > 1024px | Desktop — fixed sidebar, 3-column grid |

**Mobile pe bottom navigation bar, Desktop pe sidebar — dono alag dikhte hain par same links share karte hain.**

---

## 🔒 Security

- **Passwords hashed** — SHA-256 (demo), Firebase Auth (production)
- **Session-based auth** — har API endpoint check karta hai
- **User data isolation** — har query userId se filter hoti hai
- **Server-side validation** — medicine type fixed list se, email format check, password length check
- **Ownership verification** — dusre user ki medicine edit/delete nahi kar sakte
- **Environment variables** — API keys `.env` file mein, git mein commit nahi hote

---

## 📊 Project Stats

| Metric | Count |
|--------|-------|
| Total lines of code | ~8,300 |
| Python (backend) | ~2,450 lines |
| JavaScript (frontend) | ~2,250 lines |
| CSS (styling) | ~2,125 lines |
| HTML (templates) | ~970 lines |
| Total files | 42 |
| API endpoints | 20+ |
| Pages | 11 |
| JS modules | 9 |
| CSS files | 5 |
| Flask blueprints | 5 |
| Service layers | 4 |
| Common medicines (autocomplete) | 40+ |
| Health tips | 30 |

---

## 🗺️ User Flow

```
Sign Up / Login
      ↓
  Dashboard
  (Aaj ki medicines, stats, insights)
      ↓
  Add Medicines
  (Name, dosage, time, frequency)
      ↓
  Daily Use
  (Notifications aati hain → Take / Snooze / Skip)
      ↓
  Track Progress
  (Adherence charts, history, streaks)
      ↓
  Build Healthy Habit! ✅
```

---

## 🧗 Challenges We Faced & How We Solved Them

### 1. Push Notifications Ko Reliable Banana
**Problem:** Service Workers alag thread mein chalte hain, unka apna lifecycle hai, aur locally HTTPS chahiye testing ke liye.
**Solution:** Kaafi time laga notification → action → API call flow smooth karne mein, par finally kaam kar gaya.

### 2. Dual Database Approach
**Problem:** Firebase aur in-memory — har function do baar likhna pad raha tha.
**Solution:** `if DEMO_MODE` check har service function ke andar daala. Alag classes banane se zyada readable hai.

### 3. Mobile Pe Charts
**Problem:** Chart.js desktop pe accha dikhta tha, par phone pe cramped tha.
**Solution:** Aspect ratios, font sizes, aur legend positioning adjust kiye.

### 4. Dark Mode Across 5 CSS Files
**Problem:** Agar ek bhi color hardcode ho jaata toh dark mode toot jaata.
**Solution:** Shuru se CSS variables use kiye — design tokens early set karo!

### 5. Mobile Navigation
**Problem:** Desktop sidebar aur mobile bottom bar — dono completely alag systems hain.
**Solution:** Same links, alag design. Active states aur transitions pe kaafi back-and-forth hua.

---

## 📚 What We Learned

1. **Clear folder structure** (routes, services, templates) ne baad mein bohot headache bachaya
2. **Demo mode** extra effort ke worth hai — bina setup ke working app dikhana hackathon mein game-changer hai
3. **PWAs underrated hain** — Service Worker + manifest = installability + offline support almost free mein
4. **Charts aur streaks** boring cheezein fun banate hain — adherence 60% se 85% hoti dikhna genuinely motivating hai
5. **Mobile-first sahi approach hai** — phone ke liye design karo, desktop version khud ban jaata hai

---

## 🚀 Future Roadmap

### Short-term (2-3 weeks)
- **WhatsApp/SMS notifications** — sab log browser notifications check nahi karte
- **Drug interaction checker** — public API se basic drug interaction warning
- **PDF export** — adherence reports doctor ko dikhane ke liye

### Medium-term (1-2 months)
- **Prescription Scanner (OCR)** — photo lo, app automatically medicine details bhare
- **Family Mode** — parents/kids ki medicines ek account se manage karo
- **Doctor Dashboard** — healthcare providers apne patients ki adherence dekh sakein

### Long-term (Product Vision)
- **Smartwatch integration** — wearable notifications
- **Multi-language** — Hindi, regional languages
- **Pharmacy integration** — refill reminders
- **Hospital partnerships** — post-discharge care management

---

## 🖥️ Live Demo

### Kaise Chalayein (2 minute mein):

```bash
cd hackthon
pip install -r requirements.txt
python app.py
```

Browser mein kholein: **http://localhost:5000**

- Koi Firebase setup nahi chahiye
- Koi bhi account banao — demo mode mein hai
- Medicines add karo, reminders dekho, charts dekho — sab kuch kaam karta hai

**Koi placeholder nahi hai, koi "coming soon" nahi hai — sab kuch working hai.** ✅

---

## 🎯 Impact & Why It Matters

> "Duniya ke 50% patients apni medicines sahi se nahi lete — isliye nahi ki unhe parwah nahi, balki isliye ki unke paas sahi tools nahi hain."

MediTrack ek simple, sundar aur functional app hai jo:
- ✅ Yaad dilati hai sahi time pe
- ✅ Progress track karti hai
- ✅ Charts aur streaks se motivate karti hai
- ✅ Offline bhi kaam karti hai
- ✅ Phone pe install hoti hai
- ✅ Dark mode mein bhi sundar dikhti hai

**Agar yeh app ek insaan ko bhi apni medicines regularly lene mein madad kare — toh yeh humari jeet hai.**

---

## 🙏 Thank You!

Hum MediTrack team hain, aur hum apna project present karke bohut khush hain.

**Koi bhi questions ho toh zaroor poochiye — hum demo bhi dikha sakte hain!** 🎉

---

*Built with ❤️ by MediTrack Team — Hackathon 2026*

