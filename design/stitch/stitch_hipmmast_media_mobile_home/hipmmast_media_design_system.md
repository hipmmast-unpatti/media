---
name: "HIPMMAST Media"
description: "Warm, communal, and credible editorial design system for HIPMMAST Cab. Unpatti Ambon's Gen Z student news and article platform."
---

## Overview

HIPMMAST Media pairs the immediacy of a student community feed with the editorial trust of a modern news product. Designed for Gen Z university students reading on mobile phones in Ambon, the system balances crisp white editorial canvases and structured 1px lavender-tinted outlines with expressive headlines and candid, warm photography.

The aesthetic is **warm editorial minimalism**: clean white surfaces, generous breathing room on an 8px grid, tactile pill controls, and a restrained indigo palette punctuated only by warm gold for the "Pilihan editor" badge and five soft tinted category tones.

## Colors

Deep indigo (`#2A1570`) anchors the brand mark and wordmark, while primary indigo (`#4535C7`) drives active pills, pagination indicators, focus rings, reading progress bars, and interactive states. Soft lavender (`#F4F2FB`) and indigo tint (`#ECE9FB`) provide gentle tonal separation without heavy shadows. Warm gold (`#F5B63B`) is reserved strictly for the small "Pilihan editor" badge (gold star icon + text on an indigo-tint pill).

- **Primary & Deep Indigo:** Brand authority, active category chips, saved bookmarks, and primary interactive controls.
- **Surfaces & Outlines:** Pure white (`#FFFFFF`) cards and canvas with crisp `1px` `#E2DFF0` outlines; `#F4F2FB` lavender reserved for the footer surface.
- **Text Hierarchy:** `#17123D` for primary reading copy and headlines; `#5E5A7A` for dates, reading times, and muted metadata.
- **Category Chip Tones:** Five WCAG AA tinted surface/text pairs for `Berita`, `Kampus`, `Budaya`, `Beasiswa`, and `Opini`.

```yaml
colors:
  deep-indigo: "#2A1570"
  primary: "#4535C7"
  on-primary: "#FFFFFF"
  indigo-tint: "#ECE9FB"
  on-indigo-tint: "#2A1570"
  lavender-surface: "#F4F2FB"
  surface: "#FFFFFF"
  on-surface: "#17123D"
  on-surface-muted: "#5E5A7A"
  outline: "#E2DFF0"
  warm-gold: "#F5B63B"
  cat-berita: "#ECE9FB"
  on-cat-berita: "#2A1570"
  cat-kampus: "#DDF4F0"
  on-cat-kampus: "#0B4F47"
  cat-budaya: "#FFE8DC"
  on-cat-budaya: "#7A2E0B"
  cat-beasiswa: "#E2F5DF"
  on-cat-beasiswa: "#1F5A1A"
  cat-opini: "#FBE4EE"
  on-cat-opini: "#7A1744"
```

## Typography

A two-font pairing balances youthful character with effortless mobile legibility. **Bricolage Grotesque** (bold 700) brings editorial warmth and personality to the brand name, section headings, and article headlines. **Plus Jakarta Sans** handles all UI controls, metadata, excerpts, and body copy with clean Indonesian diacritic and letterform clarity.

All UI copy uses **sentence case**—never all-caps labels. Timestamps and engagement counts use `tabular-nums`.

```yaml
typography:
  headline-lg:
    fontFamily: "Bricolage Grotesque"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 30px
    letterSpacing: -0.3px
  headline-md:
    fontFamily: "Bricolage Grotesque"
    fontSize: 20px
    fontWeight: 700
    lineHeight: 26px
    letterSpacing: -0.2px
  title-brand:
    fontFamily: "Bricolage Grotesque"
    fontSize: 16px
    fontWeight: 700
    lineHeight: 20px
    letterSpacing: -0.1px
  body-brand:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 11px
    fontWeight: 500
    lineHeight: 14px
  body-lg:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
  label-lg:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
  body-md:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 21px
  label-md:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
  body-sm:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
```

## Layout & Spacing

Mobile-first single-column fluid layout targeting `390px` viewports on a strict **8px grid** with `16px` horizontal page margins. Horizontal carousels and chip rows bleed edge-to-edge with `16px` start padding and `12px` or `8px` gaps, allowing the next item to peek at the right edge to signal horizontal scrollability. All interactive touch targets meet or exceed `44px` in height or tap area.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 12px
  gutter-base: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 24px
  page-margin: 16px
```

## Elevation & Depth

**Flat surfaces with 1px outlines.** Cards, chips, and icon buttons sit flush on the white canvas separated by `1px` `#E2DFF0` borders rather than drop shadows. Soft shadows are reserved strictly for floating layers (such as dropdown menus or overlays). Hero photo cards use a bottom dark gradient scrim (`rgba(23, 18, 61, 0.85)` fading to transparent) to guarantee WCAG AA contrast for white headlines and author metadata.

## Shapes

Pill shapes (`9999px`) unify interactive chips, category tags, mode switchers, and action buttons. Hero feature cards use a generous `24px` corner radius, while vertical feed cards and their embedded `16:9` photos use a `16px` corner radius. Author avatars and icon buttons are circular (`9999px`).

```yaml
rounded:
  sm: 8px
  DEFAULT: 12px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Interactions feel crisp and responsive without distracting motion. Button presses, chip selection, and bookmark toggles transition color and opacity within `150ms`. Carousel scrolling uses native smooth horizontal snapping.

- **Focus state:** All interactive elements use a `2px` primary indigo (`#4535C7`) ring with a `2px` white offset (`focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-surface`).
- **Reading progress bar:** `3px` solid primary indigo (`#4535C7`) bar anchored at the top edge over an `indigo-tint` (`#ECE9FB`) track.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Warm, collegial, and credible Indonesian—spoken from one student to another without stiff bureaucracy or slang-heavy clickbait.
- **Capitalisation:** Strict sentence case across all headings, category pills, chips, buttons, and metadata.
- **Terminology:** Consistent Indonesian editorial labels ("Sorotan", "Terbaru", "menit baca", "Muat lebih banyak", "Simpan", "Tersimpan").
- **Numbers & time:** All dates are absolute (`"13 Des 2026"`), never relative (`"2 jam lalu"`). Reading time (`"4 menit baca"`, `"5 menit baca"`) and pagination counts (`"Halaman 2 dari 5"`) use `tabular-nums`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Avatar Initials** → `@components/avatar-initials.html` — `avatar-initials-default`
- **Bottom Nav** → `@components/bottom-nav.html` — `bottom-nav-default`
- **Button** → `@components/button.html` — `button-primary`, `button-secondary`, `button-primary-disabled`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-outlined`
- **Chip** → `@components/chip.html` — `chip-filter-active`, `chip-filter`, `chip-action`, `chip-with-icon`
- **Empty State** → `@components/empty-state.html` — `empty-state-default`
- **Pagination** → `@components/pagination.html` — `pagination-default`
- **Snackbar** → `@components/snackbar.html` — `snackbar-default`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-headline-md`, `typography-body`, `typography-label`
