# SmartGuide Navigation Map

## 🗺️ Complete Page Navigation Structure

### **Main Navigation Flow**

```
🏠 Home (/) 
├── 📅 Events (/events)
├── 🔐 Login (/login)
├── ✨ Register (/register)
└── 📊 Dashboard (/dashboard) [if logged in]
    ├── ➕ Create Event (/create-event)
    ├── 📅 All Events (/events)
    └── 🏠 Home (/)
```

### **Page-by-Page Navigation Details**

#### 🏠 **Home Page** (`/`)
- **Navigation Bar:**
  - Home (scroll to sections)
  - Features (scroll to sections)
  - About (scroll to sections)
  - Contact (scroll to sections)
  - Events → `/events`
  - **If logged in:**
    - Dashboard → `/dashboard`
    - Create Event → `/create-event`
    - Logout → `/logout`
  - **If not logged in:**
    - Login → `/login`
    - Register → `/register`

- **Footer Links:**
  - Home (scroll to top)
  - Events → `/events`
  - Login → `/login`
  - Register → `/register`

#### 📅 **Events Page** (`/events`)
- **Navigation Bar:**
  - ← Home → `/`
  - **If logged in:**
    - Dashboard → `/dashboard`
    - Create Event → `/create-event`
    - Logout → `/logout`
  - **If not logged in:**
    - Login → `/login`
    - Register → `/register`

- **Content Links:**
  - Create Event CTA → `/create-event`
  - View Details buttons → `/event/<event_id>`

#### 🔐 **Login Page** (`/login`)
- **Navigation Links:**
  - Create Account → `/register`
  - Back to Home → `/`
  - Browse Events → `/events`
- **Footer Links:**
  - Sign up here → `/register`
  - ← Back to SmartGuide → `/`

#### ✨ **Register Page** (`/register`)
- **Navigation Links:**
  - Sign In → `/login`
  - Back to Home → `/`
  - Browse Events → `/events`
- **Footer Links:**
  - Sign up here → `/register`
  - ← Back to SmartGuide → `/`

#### 📊 **Dashboard Page** (`/dashboard`)
- **Navigation Bar:**
  - Dashboard → `/dashboard`
  - All Events → `/events`
  - Create Event → `/create-event`
  - Home → `/`
  - **If admin:**
    - Admin Panel → `/admin`
  - Logout → `/logout`

- **Content Links:**
  - Create Event button → `/create-event`
  - View Details buttons → `/event/<event_id>`
  - Edit Event buttons → (future feature)

#### ➕ **Create Event Page** (`/create-event`)
- **Navigation Bar:**
  - Dashboard → `/dashboard`
  - All Events → `/events`
  - Home → `/`
  - Logout → `/logout`

#### 🎯 **View Event Page** (`/event/<event_id>`)
- **Navigation Bar:**
  - ← Home → `/`
  - All Events → `/events`
  - **If logged in:**
    - Dashboard → `/dashboard`
    - Create Event → `/create-event`
    - Logout → `/logout`
  - **If not logged in:**
    - Login → `/login`
    - Register → `/register`

- **Content Links:**
  - Back to Events → `/events`
  - Register/Unregister buttons (POST actions)

#### 🔧 **Admin Panel** (`/admin`)
- **Access:** Only for users with `role = 'admin'`
- **Navigation:** Accessible from dashboard if admin

### **User State-Based Navigation**

#### **🔓 Not Logged In:**
- Can view: Home, Events, Event Details
- Can access: Login, Register
- Cannot access: Dashboard, Create Event, Admin Panel

#### **🔐 Logged In:**
- Can access: Dashboard, Create Event, All Events
- Can register/unregister for events
- Can create and manage own events
- **If admin:** Can access Admin Panel

### **Cross-Page Features**

#### **📱 Responsive Navigation:**
- Mobile-friendly navigation on all pages
- Consistent header/footer across templates
- Smooth transitions and hover effects

#### **🎨 Consistent Design:**
- Same color scheme and styling
- Unified button and form styles
- Consistent spacing and typography

#### **🔗 Smart Linking:**
- Dynamic navigation based on user status
- Contextual links (e.g., "Create Event" when viewing events)
- Breadcrumb-style navigation hints

### **Navigation Best Practices Implemented**

✅ **Clear Entry Points:** Home page serves as main hub  
✅ **Logical Flow:** Login → Dashboard → Create/Manage Events  
✅ **Contextual Navigation:** Links change based on user state  
✅ **Consistent Placement:** Navigation always in header  
✅ **Mobile Responsive:** Works on all device sizes  
✅ **Accessibility:** Clear labels and logical tab order  
✅ **User Feedback:** Visual indicators for current page  

### **Quick Navigation Tips**

- **Always start at Home** (`/`) for new users
- **Use Events page** (`/events`) to discover content
- **Dashboard** (`/dashboard`) is your command center when logged in
- **Create Event** (`/create-event`) for event organizers
- **Admin Panel** (`/admin`) for administrators only

---

*This navigation structure ensures users can easily move between all features of SmartGuide while maintaining context and accessibility.*
