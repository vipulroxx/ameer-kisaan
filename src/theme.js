import { createTheme, responsiveFontSizes } from '@mui/material/styles';

// One theme for the whole app (homepage and dashboard): farm green + harvest gold.
const base = createTheme({
  palette: {
    primary: { main: '#1f4d2b', light: '#2e6b3c', dark: '#163a20', contrastText: '#ffffff' },
    secondary: { main: '#e3a51f', light: '#f0b632', dark: '#b9820f', contrastText: '#1b1300' },
    background: { default: '#fbf7ec', paper: '#ffffff' },
    text: { primary: '#1d2a1f', secondary: '#4f5d52' },
    divider: '#e7e0cc',
  },
  shape: { borderRadius: 12 },
  typography: {
    fontFamily: "'Roboto', 'Noto Sans Devanagari', Arial, sans-serif",
    h1: { fontWeight: 800 },
    h2: { fontWeight: 800 },
    h3: { fontWeight: 800 },
    h4: { fontWeight: 700 },
    h5: { fontWeight: 700 },
    h6: { fontWeight: 700 },
    button: { textTransform: 'none', fontWeight: 600 },
  },
});

const { down } = base.breakpoints;

// Phone-first component defaults. Every screen inherits these, so a narrow
// device gets tighter gutters, dialogs that use the whole width and tables
// that scroll instead of spilling off the screen.
let theme = createTheme(base, {
  components: {
    MuiButton: {
      defaultProps: { disableElevation: true },
      styleOverrides: {
        root: {
          borderRadius: 999, minHeight: 44, paddingLeft: 20, paddingRight: 20,
          [down('sm')]: { paddingLeft: 16, paddingRight: 16 },
        },
      },
    },
    MuiCard: {
      defaultProps: { elevation: 0 },
      styleOverrides: { root: { border: '1px solid #e7e0cc', borderRadius: 16 } },
    },
    MuiCardContent: {
      styleOverrides: { root: { [down('sm')]: { padding: 16, '&:last-child': { paddingBottom: 16 } } } },
    },
    MuiAppBar: { defaultProps: { elevation: 0 } },
    MuiContainer: {
      styleOverrides: { root: { [down('sm')]: { paddingLeft: 12, paddingRight: 12 } } },
    },
    MuiTab: {
      styleOverrides: {
        root: {
          textTransform: 'none', fontWeight: 600,
          [down('sm')]: { minWidth: 0, paddingLeft: 12, paddingRight: 12, fontSize: '0.82rem' },
        },
      },
    },
    MuiTabs: {
      styleOverrides: { scrollButtons: { [down('sm')]: { width: 28 } } },
    },
    MuiDialog: {
      styleOverrides: {
        paper: {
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
      styleOverrides: { root: { [down('sm')]: { padding: '14px 16px', fontSize: '1.1rem' } } },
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
      styleOverrides: { root: { [down('sm')]: { padding: '8px 10px', fontSize: '0.85rem' } } },
    },
    MuiTablePagination: {
      styleOverrides: {
        toolbar: { flexWrap: 'wrap', [down('sm')]: { paddingLeft: 8, paddingRight: 8 } },
        selectLabel: { [down('sm')]: { fontSize: '0.8rem' } },
        displayedRows: { [down('sm')]: { fontSize: '0.8rem' } },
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
        root: { maxWidth: '100%', height: 'auto', minHeight: 32 },
        sizeSmall: { minHeight: 24 },
        label: { whiteSpace: 'normal', paddingTop: 4, paddingBottom: 4 },
      },
    },
  },
});

// Headings scale down on phones instead of wrapping one word per line.
theme = responsiveFontSizes(theme, { factor: 2.4 });

export default theme;
