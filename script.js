// Custom Cursor Implementation
class CustomCursor {
    constructor() {
        this.cursor = document.getElementById('customCursor');
        this.cursorDot = this.cursor.querySelector('.cursor-dot');
        this.cursorCircle = this.cursor.querySelector('.cursor-circle');
        this.isVisible = false;
        this.isHovering = false;
        
        this.init();
    }
    
    init() {
        // Only initialize on non-touch devices
        if ('ontouchstart' in window || navigator.maxTouchPoints > 0) {
            this.hideCursor();
            return;
        }
        
        this.bindEvents();
        this.showCursor();
    }
    
    bindEvents() {
        document.addEventListener('mousemove', this.handleMouseMove.bind(this));
        document.addEventListener('mouseenter', this.showCursor.bind(this));
        document.addEventListener('mouseleave', this.hideCursor.bind(this));
        document.addEventListener('mousedown', this.handleMouseDown.bind(this));
        document.addEventListener('mouseup', this.handleMouseUp.bind(this));
        
        // Add hover effects to interactive elements
        this.addHoverEffects();
    }
    
    handleMouseMove(e) {
        if (!this.isVisible) return;
        
        // Smooth cursor movement with easing
        requestAnimationFrame(() => {
            this.cursor.style.transform = `translate(${e.clientX - 10}px, ${e.clientY - 10}px)`;
        });
    }
    
    handleMouseDown() {
        this.cursor.classList.add('click');
    }
    
    handleMouseUp() {
        this.cursor.classList.remove('click');
    }
    
    showCursor() {
        this.isVisible = true;
        this.cursor.style.opacity = '1';
    }
    
    hideCursor() {
        this.isVisible = false;
        this.cursor.style.opacity = '0';
    }
    
    addHoverEffects() {
        const interactiveElements = document.querySelectorAll('a, button, .nav-link, .social-link, .feature-card');
        
        interactiveElements.forEach(element => {
            element.addEventListener('mouseenter', () => {
                this.cursor.classList.add('hover');
                this.isHovering = true;
            });
            
            element.addEventListener('mouseleave', () => {
                this.cursor.classList.remove('hover');
                this.isHovering = false;
            });
        });
    }
}

// Scroll Animation Implementation
class ScrollAnimations {
    constructor() {
        this.animatedElements = document.querySelectorAll('.fade-in');
        this.init();
    }
    
    init() {
        this.checkElements();
        window.addEventListener('scroll', this.throttle(this.checkElements.bind(this), 100));
        window.addEventListener('resize', this.throttle(this.checkElements.bind(this), 100));
    }
    
    checkElements() {
        this.animatedElements.forEach(element => {
            if (this.isElementInViewport(element)) {
                element.classList.add('visible');
            }
        });
    }
    
    isElementInViewport(element) {
        const rect = element.getBoundingClientRect();
        const windowHeight = window.innerHeight || document.documentElement.clientHeight;
        
        return (
            rect.top <= windowHeight * 0.8 &&
            rect.bottom >= 0
        );
    }
    
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        }
    }
}

// Smooth Scrolling for Navigation Links
class SmoothScrolling {
    constructor() {
        this.init();
    }
    
    init() {
        const navLinks = document.querySelectorAll('a[href^="#"]');
        
        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                
                const targetId = link.getAttribute('href');
                const targetSection = document.querySelector(targetId);
                
                if (targetSection) {
                    const headerHeight = document.querySelector('.header').offsetHeight;
                    const targetPosition = targetSection.offsetTop - headerHeight;
                    
                    window.scrollTo({
                        top: targetPosition,
                        behavior: 'smooth'
                    });
                }
            });
        });
    }
}

// Mobile Menu Toggle
class MobileMenu {
    constructor() {
        this.menuToggle = document.getElementById('mobileMenuToggle');
        this.navList = document.querySelector('.nav-list');
        this.isOpen = false;
        
        this.init();
    }
    
    init() {
        this.menuToggle.addEventListener('click', this.toggleMenu.bind(this));
        
        // Close menu when clicking on a link
        const navLinks = this.navList.querySelectorAll('a');
        navLinks.forEach(link => {
            link.addEventListener('click', () => {
                this.closeMenu();
            });
        });
        
        // Close menu when clicking outside
        document.addEventListener('click', (e) => {
            if (!this.menuToggle.contains(e.target) && !this.navList.contains(e.target)) {
                this.closeMenu();
            }
        });
    }
    
    toggleMenu() {
        if (this.isOpen) {
            this.closeMenu();
        } else {
            this.openMenu();
        }
    }
    
    openMenu() {
        this.isOpen = true;
        this.menuToggle.classList.add('active');
        this.navList.style.display = 'flex';
        this.navList.style.flexDirection = 'column';
        this.navList.style.position = 'absolute';
        this.navList.style.top = '100%';
        this.navList.style.left = '0';
        this.navList.style.right = '0';
        this.navList.style.background = 'rgba(248, 249, 250, 0.98)';
        this.navList.style.backdropFilter = 'blur(10px)';
        this.navList.style.padding = '1rem';
        this.navList.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.1)';
        this.navList.style.borderRadius = '0 0 15px 15px';
    }
    
    closeMenu() {
        this.isOpen = false;
        this.menuToggle.classList.remove('active');
        this.navList.style.display = 'none';
    }
}

// Header Scroll Effect
class HeaderScroll {
    constructor() {
        this.header = document.querySelector('.header');
        this.lastScrollTop = 0;
        this.init();
    }
    
    init() {
        window.addEventListener('scroll', this.throttle(this.handleScroll.bind(this), 100));
    }
    
    handleScroll() {
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        
        if (scrollTop > 100) {
            this.header.style.background = 'rgba(248, 249, 250, 0.98)';
            this.header.style.boxShadow = '0 2px 20px rgba(0, 0, 0, 0.1)';
        } else {
            this.header.style.background = 'rgba(248, 249, 250, 0.95)';
            this.header.style.boxShadow = 'none';
        }
        
        this.lastScrollTop = scrollTop;
    }
    
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        }
    }
}

// Button Click Effects
class ButtonEffects {
    constructor() {
        this.init();
    }
    
    init() {
        const buttons = document.querySelectorAll('.btn');
        
        buttons.forEach(button => {
            button.addEventListener('click', this.createRipple.bind(this));
        });
    }
    
    createRipple(e) {
        const button = e.currentTarget;
        const ripple = document.createElement('span');
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        ripple.style.width = ripple.style.height = size + 'px';
        ripple.style.left = x + 'px';
        ripple.style.top = y + 'px';
        ripple.classList.add('ripple');
        
        button.appendChild(ripple);
        
        setTimeout(() => {
            ripple.remove();
        }, 600);
    }
}

// Performance Optimization
class PerformanceOptimizer {
    constructor() {
        this.init();
    }
    
    init() {
        // Preload critical resources
        this.preloadResources();
        
        // Optimize images
        this.optimizeImages();
    }
    
    preloadResources() {
        // Preload Google Fonts
        const fontLink = document.createElement('link');
        fontLink.rel = 'preload';
        fontLink.href = 'https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap';
        fontLink.as = 'style';
        document.head.appendChild(fontLink);
    }
    
    optimizeImages() {
        // Add loading="lazy" to images if any are added later
        const images = document.querySelectorAll('img');
        images.forEach(img => {
            img.loading = 'lazy';
        });
    }
}

// Initialize all classes when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Initialize custom cursor
    new CustomCursor();
    
    // Initialize scroll animations
    new ScrollAnimations();
    
    // Initialize smooth scrolling
    new SmoothScrolling();
    
    // Initialize mobile menu
    new MobileMenu();
    
    // Initialize header scroll effects
    new HeaderScroll();
    
    // Initialize button effects
    new ButtonEffects();
    
    // Initialize performance optimizations
    new PerformanceOptimizer();
    
    // Add ripple effect CSS dynamically
    const rippleCSS = `
        .btn {
            position: relative;
            overflow: hidden;
        }
        
        .ripple {
            position: absolute;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.6);
            transform: scale(0);
            animation: ripple-animation 0.6s linear;
            pointer-events: none;
        }
        
        @keyframes ripple-animation {
            to {
                transform: scale(4);
                opacity: 0;
            }
        }
    `;
    
    const style = document.createElement('style');
    style.textContent = rippleCSS;
    document.head.appendChild(style);
});

// Add some additional interactive features
window.addEventListener('load', () => {
    // Add loading animation
    document.body.classList.add('loaded');
    
    // Add parallax effect to hero section
    const hero = document.querySelector('.hero');
    if (hero) {
        window.addEventListener('scroll', () => {
            const scrolled = window.pageYOffset;
            const rate = scrolled * -0.5;
            hero.style.transform = `translateY(${rate}px)`;
        });
    }
});

// Add CSS for loaded state
const loadedCSS = `
    body {
        opacity: 0;
        transition: opacity 0.5s ease;
    }
    
    body.loaded {
        opacity: 1;
    }
`;

const loadedStyle = document.createElement('style');
loadedStyle.textContent = loadedCSS;
document.head.appendChild(loadedStyle);
