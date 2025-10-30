import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import App from './App';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#6B8DD6',
      light: '#9BB4E8',
      dark: '#4A6FB5',
    },
    secondary: {
      main: '#F78CA2',
      light: '#FFB3C1',
      dark: '#E85D7A',
    },
    success: {
      main: '#7DCFB6',
      light: '#A8E6CF',
    },
    warning: {
      main: '#FBC687',
      light: '#FFE5B4',
    },
    info: {
      main: '#9BB4E8',
      light: '#C5D5F7',
    },
    background: {
      default: 'linear-gradient(135deg, #F5F7FA 0%, #E8F0FE 100%)',
      paper: '#FFFFFF',
    },
  },
  typography: {
    fontFamily: [
      'Inter',
      '-apple-system',
      'BlinkMacSystemFont',
      '"Segoe UI"',
      'Roboto',
      '"Helvetica Neue"',
      'Arial',
      'sans-serif',
    ].join(','),
    h4: {
      fontWeight: 700,
      letterSpacing: '-0.5px',
    },
    h6: {
      fontWeight: 600,
    },
  },
  shape: {
    borderRadius: 16,
  },
  shadows: [
    'none',
    '0 2px 8px rgba(107, 141, 214, 0.08)',
    '0 4px 16px rgba(107, 141, 214, 0.12)',
    '0 8px 24px rgba(107, 141, 214, 0.15)',
    '0 12px 32px rgba(107, 141, 214, 0.18)',
    '0 16px 40px rgba(107, 141, 214, 0.20)',
    '0 20px 48px rgba(107, 141, 214, 0.22)',
    '0 24px 56px rgba(107, 141, 214, 0.24)',
  ],
  components: {
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 20,
          boxShadow: '0 4px 20px rgba(107, 141, 214, 0.08)',
          border: '1px solid rgba(107, 141, 214, 0.08)',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          textTransform: 'none',
          fontWeight: 600,
          padding: '10px 24px',
        },
        contained: {
          boxShadow: '0 4px 12px rgba(107, 141, 214, 0.2)',
          '&:hover': {
            boxShadow: '0 6px 16px rgba(107, 141, 214, 0.3)',
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          fontWeight: 500,
        },
      },
    },
  },
});

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <BrowserRouter>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <App />
      </ThemeProvider>
    </BrowserRouter>
  </React.StrictMode>
);

