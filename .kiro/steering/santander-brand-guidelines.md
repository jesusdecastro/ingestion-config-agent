# Santander Brand Guidelines for ODCS IDE

## Brand Identity

Santander is a global financial institution known for trust, innovation, and customer focus. The ODCS IDE must reflect these values through professional, reliable, and accessible design.

## Core Brand Values

1. **Trust**: Reliable, secure, professional
2. **Innovation**: Modern, forward-thinking, efficient
3. **Simplicity**: Clear, accessible, user-friendly
4. **Excellence**: High-quality, polished, attention to detail

## Color Palette

### Primary Colors

```css
/* Santander Red - Primary Brand Color */
--santander-red: #EC0000;           /* Main brand color */
--santander-red-dark: #C00000;      /* Hover/active states */
--santander-red-light: #FF3333;     /* Accents */
--santander-red-bg: #FFF5F5;        /* Light backgrounds */

/* Contrast Ratios */
/* #EC0000 on white: 4.03:1 (AA Large Text) */
/* #C00000 on white: 5.74:1 (AA Normal Text) */
/* White on #EC0000: 5.24:1 (AA Normal Text) */
```

### Secondary Colors

```css
/* Neutral Grays - Professional Palette */
--gray-900: #1A1A1A;    /* Headings, primary text */
--gray-800: #333333;    /* Body text */
--gray-700: #4D4D4D;    /* Secondary text */
--gray-600: #666666;    /* Tertiary text */
--gray-500: #808080;    /* Disabled text */
--gray-400: #999999;    /* Borders, dividers */
--gray-300: #CCCCCC;    /* Light borders */
--gray-200: #E5E5E5;    /* Backgrounds */
--gray-100: #F5F5F5;    /* Light backgrounds */
--gray-50: #FAFAFA;     /* Subtle backgrounds */

/* White */
--white: #FFFFFF;       /* Primary background */
```

### Semantic Colors

```css
/* Success - Financial Positive */
--success: #00A650;     /* Green for positive actions */
--success-bg: #E8F5E9;  /* Light green background */
--success-border: #81C784;

/* Warning - Attention Required */
--warning: #FF9500;     /* Orange for warnings */
--warning-bg: #FFF3E0;  /* Light orange background */
--warning-border: #FFB74D;

/* Error - Critical Issues */
--error: #D32F2F;       /* Red for errors (not brand red) */
--error-bg: #FFEBEE;    /* Light red background */
--error-border: #E57373;

/* Info - Informational */
--info: #1976D2;        /* Blue for information */
--info-bg: #E3F2FD;     /* Light blue background */
--info-border: #64B5F6;
```

## Typography

### Font Family

```css
/* Primary Font Stack */
--font-primary: -apple-system, BlinkMacSystemFont, 'Segoe UI', 
                'Roboto', 'Helvetica Neue', Arial, sans-serif;

/* Monospace for Code */
--font-mono: 'SF Mono', 'Monaco', 'Inconsolata', 'Fira Code',
             'Droid Sans Mono', 'Source Code Pro', monospace;
```

### Font Weights

```css
--font-weight-regular: 400;   /* Body text */
--font-weight-medium: 500;    /* Emphasis */
--font-weight-semibold: 600;  /* Subheadings */
--font-weight-bold: 700;      /* Headings */
```

### Typography Scale

```css
/* Santander-specific scale */
--font-size-hero: 40px;       /* Hero titles */
--font-size-h1: 32px;         /* Page titles */
--font-size-h2: 24px;         /* Section headers */
--font-size-h3: 18px;         /* Subsection headers */
--font-size-body: 16px;       /* Body text */
--font-size-small: 14px;      /* Secondary text */
--font-size-caption: 12px;    /* Captions, metadata */
```

## Logo Usage

### Logo Specifications

- **Primary Logo**: Santander wordmark with flame symbol
- **Minimum Size**: 120px width for digital
- **Clear Space**: Minimum 16px around logo
- **Background**: White or light gray only
- **Never**: Distort, rotate, or recolor the logo

### Logo Placement

```
Header: Left-aligned, 24px from top, 24px from left
Footer: Centered or left-aligned
Loading Screens: Centered vertically and horizontally
```

## Component Styling

### Buttons

```css
/* Primary Button - Santander Red */
.btn-primary {
    background: var(--santander-red);
    color: white;
    border: none;
    padding: 12px 24px;
    border-radius: 8px;
    font-weight: 600;
    transition: background 0.2s ease;
}

.btn-primary:hover {
    background: var(--santander-red-dark);
}

.btn-primary:active {
    background: #A00000;
}

/* Secondary Button - Outlined */
.btn-secondary {
    background: white;
    color: var(--santander-red);
    border: 2px solid var(--santander-red);
    padding: 12px 24px;
    border-radius: 8px;
    font-weight: 600;
}

.btn-secondary:hover {
    background: var(--santander-red-bg);
}
```

### Cards

```css
.card {
    background: white;
    border: 1px solid var(--gray-300);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.card:hover {
    box-shadow: 0 4px 16px rgba(236, 0, 0, 0.12);
    border-color: var(--santander-red-light);
}
```

### Headers

```css
.header {
    background: linear-gradient(90deg, 
                var(--santander-red) 0%, 
                var(--santander-red-dark) 100%);
    color: white;
    padding: 16px 24px;
    box-shadow: 0 2px 8px rgba(236, 0, 0, 0.2);
}
```

### Navigation

```css
.nav-item {
    color: var(--gray-700);
    padding: 8px 16px;
    border-radius: 6px;
    transition: all 0.2s ease;
}

.nav-item:hover {
    background: var(--santander-red-bg);
    color: var(--santander-red);
}

.nav-item.active {
    background: var(--santander-red);
    color: white;
}
```

## Spacing System

### Santander-Specific Spacing

```css
/* 8-point grid system */
--space-xs: 4px;    /* Tight spacing */
--space-sm: 8px;    /* Small spacing */
--space-md: 16px;   /* Medium spacing */
--space-lg: 24px;   /* Large spacing */
--space-xl: 32px;   /* Extra large spacing */
--space-xxl: 48px;  /* Section spacing */
```

### Component Spacing

- **Button padding**: 12px 24px (vertical horizontal)
- **Card padding**: 24px
- **Section margins**: 32-48px
- **Element gaps**: 16px between related items

## Iconography

### Icon Style

- **Style**: Outlined, 2px stroke weight
- **Size**: 16px, 20px, 24px (multiples of 4)
- **Color**: Match text color or Santander red for emphasis
- **Spacing**: 8px from adjacent text

### Common Icons

```
✓ Success/Complete
✗ Error/Close
⚠ Warning
ℹ Information
→ Navigation/Next
← Back
⋮ Menu/Options
+ Add/Create
− Remove/Delete
⚙ Settings
```

## Imagery

### Photography Style

- **Professional**: High-quality, well-lit
- **Authentic**: Real people, real situations
- **Diverse**: Represent global customer base
- **Optimistic**: Positive, forward-looking

### Image Treatment

- **Aspect Ratios**: 16:9, 4:3, 1:1
- **Overlays**: Santander red gradient at 40% opacity
- **Filters**: Slight warmth, high contrast
- **Quality**: Minimum 1920px width for hero images

## Animation

### Brand Animation Principles

1. **Confident**: Smooth, purposeful movements
2. **Efficient**: Quick transitions (150-250ms)
3. **Professional**: Subtle, not distracting
4. **Consistent**: Same easing across app

### Easing Functions

```css
--ease-in-out: cubic-bezier(0.4, 0.0, 0.2, 1);
--ease-out: cubic-bezier(0.0, 0.0, 0.2, 1);
--ease-in: cubic-bezier(0.4, 0.0, 1, 1);
```

### Loading States

```css
/* Santander Red Spinner */
.spinner {
    border: 3px solid var(--gray-200);
    border-top-color: var(--santander-red);
    border-radius: 50%;
    width: 40px;
    height: 40px;
    animation: spin 0.8s linear infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}
```

## Accessibility

### Contrast Requirements

All text must meet WCAG AA standards:

```
Santander Red (#EC0000) on white: 4.03:1
- ✓ Large text (18pt+)
- ✗ Normal text (use dark red #C00000 instead)

Dark Red (#C00000) on white: 5.74:1
- ✓ Normal text
- ✓ Large text

White on Santander Red: 5.24:1
- ✓ Normal text
- ✓ Large text
```

### Focus States

```css
:focus-visible {
    outline: 2px solid var(--santander-red);
    outline-offset: 2px;
    border-radius: 4px;
}
```

## Responsive Behavior

### Breakpoints

```css
/* Mobile First */
--breakpoint-sm: 640px;   /* Small tablets */
--breakpoint-md: 768px;   /* Tablets */
--breakpoint-lg: 1024px;  /* Laptops */
--breakpoint-xl: 1280px;  /* Desktops */
--breakpoint-xxl: 1536px; /* Large screens */
```

### Mobile Adaptations

- **Logo**: Smaller version (80px width)
- **Navigation**: Hamburger menu
- **Buttons**: Full width on mobile
- **Cards**: Single column layout
- **Spacing**: Reduced to 16px margins

## Voice and Tone

### Writing Style

- **Professional**: Clear, authoritative
- **Helpful**: Supportive, guiding
- **Concise**: Direct, no fluff
- **Positive**: Optimistic, solution-focused

### Example Copy

```
✓ "Create your DataContract"
✗ "Let's create an awesome DataContract!"

✓ "Session saved successfully"
✗ "Yay! Your session has been saved! 🎉"

✓ "Review and accept changes"
✗ "Check out these cool changes we made!"
```

## Error Messages

### Error Message Format

```
[Icon] [Clear Problem] [Actionable Solution]

Example:
⚠ Contract ID is required
→ Provide a unique identifier for your contract

✗ Validation failed
→ Fix the 3 errors highlighted below
```

## Success States

### Success Message Format

```
✓ [Action Completed] [Optional Next Step]

Example:
✓ Contract saved
→ Continue to validation

✓ Changes applied
→ Review in the editor
```

## Loading States

### Loading Message Format

```
[Spinner] [Action in Progress]

Example:
⏳ Loading session...
⏳ Validating contract...
⏳ Connecting to AI...
```

## Brand Don'ts

### Never

- Use Santander red for error states (use semantic error red)
- Combine Santander red with other bright colors
- Use gradients except for headers/hero sections
- Distort or modify the logo
- Use decorative fonts
- Add excessive animations
- Use emoji in professional contexts
- Create custom icons (use standard set)

## Implementation Checklist

### Every Component Must

- [ ] Use Santander red for primary actions
- [ ] Meet WCAG AA contrast requirements
- [ ] Follow 8-point spacing grid
- [ ] Use approved typography scale
- [ ] Include proper focus states
- [ ] Work on mobile devices
- [ ] Load in < 3 seconds
- [ ] Use professional tone

## Brand Review Process

### Before Launch

1. **Visual Review**: Check color usage, spacing, typography
2. **Accessibility Audit**: Verify contrast, keyboard nav, screen readers
3. **Mobile Testing**: Test on actual devices
4. **Performance Check**: Measure load times
5. **Copy Review**: Ensure professional tone
6. **Brand Compliance**: Verify logo usage, color palette

## Resources

### Design Assets

- Santander Logo (SVG, PNG)
- Color Palette (CSS variables)
- Icon Library (SVG sprites)
- Typography Specimens

### Tools

- Figma Brand Kit
- Color Contrast Checker
- Logo Usage Guidelines
- Component Library

## Contact

For brand questions or approvals:
- Brand Team: brand@santander.com
- Design System: design-system@santander.com
