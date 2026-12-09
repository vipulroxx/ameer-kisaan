import React, { useEffect, useState } from 'react';
import { Routes, Route, Navigate, useNavigate, useParams, useLocation } from 'react-router-dom';
import { Container, Box, Typography, AppBar, Toolbar, Tabs, Tab, CircularProgress } from '@mui/material';
import { ThemeProvider } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { MotionConfig } from 'framer-motion';
import theme from './theme';
import { FaCloudSun, FaLeaf, FaSeedling, FaBug, FaLandmark, FaWarehouse, FaComments, FaRobot, FaUserShield } from 'react-icons/fa';
import CropRecommendation from './Components/dashboard/CropRecommendation';
import CropSelection from './Components/dashboard/CropSelection';
import NavigationBar from './Components/dashboard/NavigationBar';
import WeatherCard from './Components/dashboard/WeatherCard';
import GovernmentSchemes from './Components/ecommerce/GovernmentSchemes';
import Forum from './Components/ecommerce/Forum';
import InventoryManagement from './Components/ecommerce/InventoryManagement';
import Profile from './Components/auth/Profile';
import Settings from './Components/auth/Settings';
import Registration from './Components/auth/Registration';
import Login from './Components/auth/Login';
import IssuesScreen from './Components/risk_management/IssuesScreen';
import KisaanAssistant from './Components/collaboration/KisaanAssistant';
import HomePage from './Components/landing/HomePage';
import AdminPanel from './Components/admin/AdminPanel';
import { authApi, onSessionChange } from './Components/services/api';
import { getPreferences } from './Components/services/preferences';
import { LanguageProvider, useCopy } from './Components/i18n';
import './App.css';

const COPY = {
  en: { footer: 'Ameer Kisaan © {y}. Free for Jharkhand farmers. Kisan Call Centre: 1800-180-1551', created: 'Account created. Please log in.', loginFailed: 'Login failed.', registerFailed: 'Registration failed.' },
  hi: { footer: 'अमीर किसान © {y}। झारखंड के किसानों के लिए निःशुल्क। किसान कॉल सेंटर: 1800-180-1551', created: 'खाता बन गया। कृपया लॉग इन करें।', loginFailed: 'लॉग इन नहीं हो सका।', registerFailed: 'पंजीकरण नहीं हो सका।' },
};

const Footer = () => {
  const { t } = useCopy(COPY);
  return (
    <AppBar component="footer" position="static" color="inherit" className="app-footer" sx={{ bgcolor: 'brand.main', color: 'brand.contrastText' }}>
      <Toolbar variant="dense" sx={{ minHeight: { xs: 48, sm: 56 }, justifyContent: 'center' }}>
        <Typography variant="body2" color="inherit" sx={{ textAlign: 'center', fontSize: { xs: '0.8rem', sm: '0.9rem' } }}>
          {t('footer', { y: new Date().getFullYear() })}
        </Typography>
      </Toolbar>
    </AppBar>
  );
};

// One list drives both the tab bar and what is rendered, so labels and
// screens can never drift out of step again. Labels come from COMMON.tabs (i18n).
// `go` lets one screen hand off to another, e.g. "Ask Kisaan AI" from a scheme card.
const TABS = [
  { key: 'weather', icon: <FaCloudSun className="icon" />, render: () => <WeatherCard /> },
  { key: 'crops', icon: <FaLeaf className="icon" />, render: ({ state }) => <CropSelection trackCrop={state?.track} /> },
  {
    key: 'recommendations', icon: <FaSeedling className="icon" />,
    render: ({ go }) => <CropRecommendation onTrack={(crop) => go('crops', { track: crop })} />,
  },
  { key: 'issues', icon: <FaBug className="icon" />, render: ({ go }) => <IssuesScreen onAsk={(ask) => go('assistant', { ask })} /> },
  { key: 'assistant', icon: <FaRobot className="icon" />, render: ({ state }) => <KisaanAssistant initialQuestion={state?.ask} /> },
  { key: 'schemes', icon: <FaLandmark className="icon" />, render: ({ go }) => <GovernmentSchemes onAsk={(ask) => go('assistant', { ask })} /> },
  { key: 'inventory', icon: <FaWarehouse className="icon" />, render: () => <InventoryManagement /> },
  { key: 'forum', icon: <FaComments className="icon" />, render: () => <Forum /> },
];

// Only shown to admins; the API also refuses every admin call from anyone else.
const ADMIN_TAB = { key: 'admin', icon: <FaUserShield className="icon" />, render: () => <AdminPanel /> };
const tabsFor = (user) => (user && user.role === 'admin' ? [...TABS, ADMIN_TAB] : TABS);

const PAGES = ['profile', 'settings'];

// The start screen chosen in Settings, if it is still one this user can open.
const startPath = (user) => {
  const { startTab } = getPreferences();
  return `/app/${tabsFor(user).some((t) => t.key === startTab) ? startTab : 'weather'}`;
};

function useSignOut() {
  const navigate = useNavigate();
  return async () => {
    await authApi.logout().catch(() => {});
    navigate('/');
  };
}

// Navigation bar + footer around the login, registration and dashboard pages.
function Shell({ user, children }) {
  const navigate = useNavigate();
  const signOut = useSignOut();
  // Menu keys: Profile, Settings, Logout, or any tab key (e.g. 'assistant').
  const handleMenuSelect = (menu) => {
    if (menu === 'Profile') navigate('/app/profile');
    else if (menu === 'Settings') navigate('/app/settings');
    else if (menu === 'Logout') signOut();
    else navigate(`/app/${menu}`);
  };
  return (
    <Box className="app-shell">
      <NavigationBar
        appName="Ameer Kisaan"
        onMenuSelect={handleMenuSelect}
        onHomeClick={() => navigate('/')}
        isAuthenticated={!!user}
        user={user}
      />
      <Container className="main-container">
        <Box position="relative" className="content-box">{children}</Box>
      </Container>
      <Footer />
    </Box>
  );
}

function AuthPage({ mode }) {
  const navigate = useNavigate();
  const { t } = useCopy(COPY);
  const location = useLocation();
  const [error, setError] = useState('');
  const notice = location.state?.notice || '';
  const goTo = (path) => { setError(''); navigate(path); };

  const handleLogin = async ({ email, password }) => {
    setError('');
    try {
      // No navigate() here: once the session updates `user`, GuestOnly sends
      // the user on to where they were going.
      await authApi.login(email, password);
    } catch (e) {
      setError(e.message || t('loginFailed'));
    }
  };

  const handleRegister = async (userData) => {
    setError('');
    try {
      await authApi.register(userData);
      navigate('/login', { state: { notice: t('created') } });
    } catch (e) {
      setError(e.message || t('registerFailed'));
    }
  };

  return (
    <Box>
      {notice && mode === 'login' && <Typography color="primary" align="center" sx={{ mt: 1 }}>{notice}</Typography>}
      {mode === 'register' ? (
        <Registration onRegister={handleRegister} error={error} toggleForm={() => goTo('/login')} />
      ) : (
        <Login onLogin={handleLogin} error={error} toggleForm={() => goTo('/register')} />
      )}
    </Box>
  );
}

function Dashboard({ user }) {
  const { view } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const { t } = useCopy();
  const signOut = useSignOut();
  const [hoveredTab, setHoveredTab] = useState(null);

  const tabs = tabsFor(user).map((x) => ({ ...x, label: t(`tabs.${x.key}`) }));
  const go = (key, state) => navigate(`/app/${key}`, { state: { ...state, at: Date.now() } });
  const tabIndex = tabs.findIndex((t) => t.key === view);
  if (tabIndex === -1 && !PAGES.includes(view)) return <Navigate to={startPath(user)} replace />;
  const activeTab = tabs[tabIndex];

  return (
    <Box>
      <Box display="flex" justifyContent="center" mb={{ xs: 2, sm: 3 }} sx={{ mx: { xs: -1.5, sm: 0 } }}>
        <Tabs
          value={tabIndex === -1 ? false : tabIndex}
          onChange={(e, i) => navigate(`/app/${tabs[i].key}`)}
          variant="scrollable"
          scrollButtons="auto"
          allowScrollButtonsMobile
          sx={{ maxWidth: '100%' }}
        >
          {tabs.map((t, i) => (
            <Tab
              key={t.key}
              label={<>{t.icon} {t.label}</>}
              className={`tab ${hoveredTab === i ? 'hovered' : ''}`}
              onMouseEnter={() => setHoveredTab(i)}
              onMouseLeave={() => setHoveredTab(null)}
            />
          ))}
        </Tabs>
      </Box>
      <Box>
        {activeTab && activeTab.render({ go, state: location.state })}
        {view === 'profile' && <Profile userDetails={user} />}
        {view === 'settings' && <Settings user={user} tabs={tabs} onLogout={signOut} />}
      </Box>
    </Box>
  );
}

// Login/registration pages: once logged in, continue to the page the user
// originally asked for (or the dashboard).
function GuestOnly({ user, children }) {
  const location = useLocation();
  if (user) return <Navigate to={location.state?.from || startPath(user)} replace />;
  return children;
}

function RequireAuth({ user, children }) {
  const location = useLocation();
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return children;
}

function App() {
  const [user, setUser] = useState(null);
  const [restoring, setRestoring] = useState(true);

  // Resume an existing session (HttpOnly refresh cookie) and react to expiry.
  useEffect(() => {
    const off = onSessionChange((u) => setUser(u));
    authApi.restore().finally(() => setRestoring(false));
    return off;
  }, []);

  return (
    <LanguageProvider>
    {/* Light or dark follows the phone unless chosen in Settings → Appearance. */}
    <ThemeProvider theme={theme} defaultMode="system" disableTransitionOnChange>
      <CssBaseline enableColorScheme />
      {/* Animations respect the phone's "reduce motion" setting. */}
      <MotionConfig reducedMotion="user">
      {restoring ? (
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="100vh"><CircularProgress /></Box>
      ) : (
        <Routes>
          <Route path="/" element={<HomePage isAuthenticated={!!user} />} />
          <Route path="/login" element={<GuestOnly user={user}><Shell user={user}><AuthPage mode="login" /></Shell></GuestOnly>} />
          <Route path="/register" element={<GuestOnly user={user}><Shell user={user}><AuthPage mode="register" /></Shell></GuestOnly>} />
          <Route path="/app" element={<Navigate to={startPath(user)} replace />} />
          <Route path="/app/:view" element={<RequireAuth user={user}><Shell user={user}><Dashboard user={user} /></Shell></RequireAuth>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
      </MotionConfig>
    </ThemeProvider>
    </LanguageProvider>
  );
}

export default App;
