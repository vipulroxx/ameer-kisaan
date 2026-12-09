import { createTheme, responsiveFontSizes, alpha } from '@mui/material/styles';

// One theme for the whole app, in a light and a dark colour scheme.
// Brand: deep farm green + harvest gold. Every text colour below meets WCAG AA
// (4.5:1) on its background in both schemes. Screens use palette tokens
// (background.paper, surface.main, tint.main, text.secondary …), never raw hex,
// so they follow the scheme automatically.
//
// The scheme follows the phone's setting by default; Settings → Appearance can
// pin it to light or dark (MUI stores that choice in localStorage).

const FONT = "'Noto Sans', 'Noto Sans Devanagari', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif";

const light = {
  primary: { main: '#1f5130', light: '#2e7044', dark: '#143a21', contrastText: '#ffffff' },
  secondary: { main: '#e3a51f', light: '#f0bd4f', dark: '#a8760c', contrastText: '#1b1300' },
  background: { default: '#f7f4ea', paper: '#ffffff' },
  text: { primary: '#17231a', secondary: '#46534a' },
  divider: '#e4dcc6',
  success: { main: '#2e7d32' },
  info: { main: '#0b6aa2' },
  warning: { main: '#b26a00' },
  error: { main: '#c62828' },
  // Tinted section background (landing bands, chat area) and soft accent fill (icon tiles, chips).
  surface: { main: '#f1ead6', contrastText: '#17231a' },
  tint: { main: '#e4efe1', contrastText: '#1f5130' },
  // The deep green used for the hero, header and footer in both schemes.
  brand: { main: '#163d23', contrastText: '#ffffff' },
};

const dark = {
  primary: { main: '#7fd497', light: '#a3e3b5', dark: '#4fae6c', contrastText: '#062411' },
  secondary: { main: '#f2c14e', light: '#f7d47f', dark: '#c99a2b', contrastText: '#1b1300' },
  background: { default: '#0c140f', paper: '#141f18' },
  text: { primary: '#e9f0ea', secondary: '#aebcb2' },
  divider: 'rgba(233, 240, 234, 0.13)',
  success: { main: '#81c784' },
  info: { main: '#6cc3f5' },
  warning: { main: '#ffb74d' },
  error: { main: '#ef7a7a' },
  surface: { main: '#111b15', contrastText: '#e9f0ea' },
  tint: { main: 'rgba(127, 212, 151, 0.14)', contrastText: '#a3e3b5' },
  brand: { main: '#0f2a18', contrastText: '#ffffff' },
};

const { down } = createTheme().breakpoints; // default breakpoints, for the component overrides
const v = (theme) => theme.vars || theme;

let theme = createTheme({
  cssVariables: { colorSchemeSelector: 'data-color-scheme' },
  colorSchemes: { light: { palette: light }, dark: { palette: dark } },
  // One corner system everywhere (sx borderRadius n = n × 8px):
  //   surfaces (cards, panels, headers, dialogs) 16px = 2 · tiles and inputs 12px = 1.5 · pills 999 · avatars 50%.
  // One spacing rhythm: 8px grid; page sections 24px apart (Stack spacing 3); card padding 20px phone / 24px wider;
  // gaps inside a card 12–16px (1.5–2); grids spacing 2.
  shape: { borderRadius: 8 },
  typography: {
    fontFamily: FONT,
    // Farmers read on small, bright-sunlight screens: larger body text, generous line height.
    body1: { fontSize: '1rem', lineHeight: 1.65 },
    body2: { fontSize: '0.9375rem', lineHeight: 1.6 },
    caption: { fontSize: '0.8125rem', lineHeight: 1.5 },
    h1: { fontWeight: 700, letterSpacing: '-0.02em' },
    h2: { fontWeight: 700, letterSpacing: '-0.015em' },
    h3: { fontWeight: 700 },
    h4: { fontWeight: 700 },
    h5: { fontWeight: 700 },
    h6: { fontWeight: 700, lineHeight: 1.4 },
    subtitle1: { fontWeight: 700 },
    button: { textTransform: 'none', fontWeight: 700, fontSize: '1rem' },
  },
  // Phone-first component defaults. Every screen inherits these, so a narrow
  // device gets tighter gutters, dialogs that use the whole width, tables that
  // scroll instead of spilling off the screen, and touch targets of 44-48px.
  components: {
    MuiCssBaseline: {
      styleOverrides: (t) => ({
        body: { WebkitFontSmoothing: 'antialiased', MozOsxFontSmoothing: 'grayscale' },
        // A clear keyboard focus ring everywhere (mouse and touch clicks don't show it).
        ':focus-visible': { outline: `3px solid ${v(t).palette.secondary.main}`, outlineOffset: 2 },
        '@media (prefers-reduced-motion: reduce)': {
          '*, *::before, *::after': {
            animationDuration: '0.01ms !important', animationIterationCount: '1 !important',
            transitionDuration: '0.01ms !important', scrollBehavior: 'auto !important',
          },
        },
      }),
    },
    MuiButton: {
      defaultProps: { disableElevation: true },
      styleOverrides: {
        root: {
          borderRadius: 999, minHeight: 48, paddingLeft: 22, paddingRight: 22,
          [down('sm')]: { paddingLeft: 18, paddingRight: 18 },
        },
        sizeSmall: { minHeight: 40, fontSize: '0.9375rem', paddingLeft: 14, paddingRight: 14 },
        containedPrimary: ({ theme: t }) => ({
          backgroundImage: `linear-gradient(135deg, ${v(t).palette.primary.light}, ${v(t).palette.primary.main})`,
        }),
      },
    },
    MuiIconButton: {
      styleOverrides: { root: { minWidth: 44, minHeight: 44 }, sizeSmall: { minWidth: 40, minHeight: 40 } },
    },
    MuiTypography: {
      // Small labels are text, not headings: keeps the heading outline clean for screen readers.
      defaultProps: { variantMapping: { subtitle1: 'p', subtitle2: 'p' } },
    },
    MuiPaper: {
      // Dark mode: no white overlay on elevated surfaces; colours come from the palette.
      styleOverrides: { root: { backgroundImage: 'none' } },
    },
    MuiCard: {
      defaultProps: { elevation: 0 },
      styleOverrides: {
        root: ({ theme: t }) => ({
          border: `1px solid ${v(t).palette.divider}`, borderRadius: 16,
          boxShadow: '0 1px 2px rgba(16, 32, 20, 0.04), 0 8px 24px -12px rgba(16, 32, 20, 0.12)',
          ...t.applyStyles('dark', { boxShadow: 'none' }),
        }),
      },
    },
    MuiCardContent: {
      styleOverrides: { root: { padding: 24, '&:last-child': { paddingBottom: 24 }, [down('sm')]: { padding: 20, '&:last-child': { paddingBottom: 20 } } } },
    },
    MuiAppBar: { defaultProps: { elevation: 0 } },
    MuiContainer: {
      styleOverrides: { root: { [down('sm')]: { paddingLeft: 16, paddingRight: 16 } } },
    },
    MuiTextField: { defaultProps: { variant: 'outlined' } },
    MuiOutlinedInput: {
      styleOverrides: { root: { borderRadius: 12 }, input: { paddingTop: 14, paddingBottom: 14 } },
    },
    MuiInputLabel: { styleOverrides: { root: { fontSize: '1rem' } } },
    MuiFormHelperText: { styleOverrides: { root: { fontSize: '0.8125rem', marginLeft: 4 } } },
    MuiAlert: {
      styleOverrides: { root: { borderRadius: 12, alignItems: 'flex-start' }, message: { fontSize: '0.9375rem' } },
    },
    MuiTab: {
      styleOverrides: {
        root: {
          textTransform: 'none', fontWeight: 700, minHeight: 48,
          [down('sm')]: { minWidth: 0, paddingLeft: 12, paddingRight: 12, fontSize: '0.875rem' },
        },
      },
    },
    MuiTabs: {
      styleOverrides: { scrollButtons: { [down('sm')]: { width: 28 } } },
    },
    MuiDialog: {
      styleOverrides: {
        paper: {
          borderRadius: 20,
          [down('sm')]: {
            margin: 12,
            width: 'calc(100% - 24px)',
            maxWidth: 'calc(100% - 24px)',
            maxHeight: 'calc(100% - 24px)',
          },
        },
      },
    },
    MuiDialogTitle: {
      styleOverrides: { root: { [down('sm')]: { padding: '14px 16px', fontSize: '1.15rem' } } },
    },
    MuiDialogContent: {
      styleOverrides: { root: { [down('sm')]: { padding: '8px 16px' } } },
    },
    MuiDialogActions: {
      styleOverrides: { root: { flexWrap: 'wrap', gap: 8, '& > :not(style) ~ :not(style)': { marginLeft: 0 } } },
    },
    MuiTableContainer: {
      styleOverrides: { root: { overflowX: 'auto', WebkitOverflowScrolling: 'touch' } },
    },
    MuiTableCell: {
      styleOverrides: { root: { [down('sm')]: { padding: '10px 10px', fontSize: '0.875rem' } } },
    },
    MuiTablePagination: {
      styleOverrides: {
        toolbar: { flexWrap: 'wrap', [down('sm')]: { paddingLeft: 8, paddingRight: 8 } },
        selectLabel: { [down('sm')]: { fontSize: '0.8125rem' } },
        displayedRows: { [down('sm')]: { fontSize: '0.8125rem' } },
        input: { [down('sm')]: { marginRight: 12 } },
        actions: { [down('sm')]: { marginLeft: 8 } },
      },
    },
    MuiSnackbar: {
      styleOverrides: { root: { [down('sm')]: { left: 12, right: 12, bottom: 12 } } },
    },
    MuiChip: {
      // Long chip labels (suggestions, sources) wrap instead of overflowing.
      styleOverrides: {
        root: { maxWidth: '100%', height: 'auto', minHeight: 32, fontWeight: 600 },
        sizeSmall: { minHeight: 26 },
        label: { whiteSpace: 'normal', paddingTop: 4, paddingBottom: 4 },
      },
    },
    MuiTooltip: {
      styleOverrides: { tooltip: { fontSize: '0.8125rem' } },
    },
    MuiLinearProgress: {
      styleOverrides: { root: { borderRadius: 999, height: 8 }, bar: { borderRadius: 999 } },
    },
    MuiListItemButton: {
      styleOverrides: { root: { minHeight: 48, borderRadius: 12 } },
    },
    MuiMenuItem: {
      styleOverrides: { root: { minHeight: 48 } },
    },
  },
});

// Headings scale down on phones instead of wrapping one word per line.
theme = responsiveFontSizes(theme, { factor: 2.4 });

// For chart.js and other places that need concrete colours rather than CSS variables.
export const chartColors = (dark) => ({
  hot: dark ? '#ff9e66' : '#d84315',
  cold: dark ? '#7cb8ff' : '#1565c0',
  rain: dark ? alpha('#6cc3f5', 0.55) : alpha('#1e88e5', 0.45),
  rainLine: dark ? '#6cc3f5' : '#1e88e5',
  grid: dark ? 'rgba(233, 240, 234, 0.10)' : 'rgba(23, 35, 26, 0.08)',
  text: dark ? '#aebcb2' : '#46534a',
});

export default theme;
