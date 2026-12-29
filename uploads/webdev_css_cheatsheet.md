# Web Development — Responsive Flexbox & Grid Cheat Sheet

## 1. Center Anything with Flexbox
```css
.center {
  display: flex;
  align-items: center;
  justify-content: center;
}
```

## 2. Auto-Responsive Card Grid (No Extra Media Queries!)
```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 20px;
}
```

## 3. Sticky Frosted Navbar
```css
.navbar {
  position: sticky;
  top: 0;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px);
}
```

## 4. Clean Mobile Breakpoint
```css
@media (max-width: 768px) {
  .two-col { grid-template-columns: 1fr; }
}
```
