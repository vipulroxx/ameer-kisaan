import React, { useEffect, useState } from 'react';
import { Routes, Route, Navigate, useNavigate, useParams, useLocation } from 'react-router-dom';
import { Container, Box, Typography, AppBar, Toolbar, CircularProgress } from '@mui/material';
import { ThemeProvider } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { MotionConfig } from 'framer-motion';
import theme from './theme';
import CropRecommendation from './Components/dashboard/CropRecommendation';
import CropSelection from './Components/dashboard/CropSelection';
import NavigationBar from './Components/dashboard/NavigationBar';
import WeatherCard from './Components/dashboard/WeatherCard';
import TodayScreen from './Components/dashboard/TodayScreen';
import { BottomBar, SideMenu, SubTabs, groupOf, groupsFor, BOTTOM_BAR_HEIGHT } from './Components/dashboard/AppNavigation';
import GovernmentSchemes from './Components/ecommerce/GovernmentSchemes';
import Forum from './Components/ecommerce/Forum';
import InventoryManagement from './Components/ecommerce/InventoryManagement';
import Profile from './Components/auth/Profile';
import Settings from './Components/auth/Settings';
import Registration from './Components/auth/Registration';
import Login from './Components/auth/Login';
import AccountNeeded from './Components/auth/AccountNeeded';
import IssuesScreen from './Components/risk_management/IssuesScreen';
import KisaanAssistant from './Components/collaboration/KisaanAssistant';
import HomePage from './Components/landing/HomePage';
import AdminPanel from './Components/admin/AdminPanel';
import TutorialGate from './Components/tutorial/TutorialGate';
import { hasTutorial } from './Components/tutorial/tutorials';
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

// Every screen, by URL key (/app/<key>). How they are grouped into the bottom bar / side
// menu lives in AppNavigation.js. `go` lets one screen hand off to another, e.g.
// "Ask Kisaan AI" from a scheme card.
const SCREENS = {
  today: ({ go, user }) => <TodayScreen user={user} onGo={go} />,
  weather: () => <WeatherCard />,
  crops: ({ state }) => <CropSelection trackCrop={state?.track} />,
  guide: ({ go }) => <CropSelection view="guide" onTrack={(crop) => go('crops', { track: crop })} />,
  recommendations: ({ go }) => <CropRecommendation onTrack={(crop) => go('crops', { track: crop })} />,
  issues: ({ go }) => <IssuesScreen onAsk={(ask) => go('assistant', { ask })} />,
  assistant: ({ go, state }) => (
    <KisaanAssistant initialQuestion={state?.ask} onOpen={(view) => go(view)} onOpenScheme={(scheme) => go('schemes', { scheme })} />
  ),
  schemes: ({ go, state }) => <GovernmentSchemes focus={state?.scheme} onAsk={(ask) => go('assistant', { ask })} />,
  inventory: () => <InventoryManagement />,
  forum: () => <Forum />,
  // Only reachable by admins; the API also refuses every admin call from anyone else.
  admin: () => <AdminPanel />,
};

// Screens this user may open, in menu order (used for routing and the Settings start-screen list).
const tabsFor = (user) => groupsFor(user).flatMap((g) => g.views);

const PAGES = ['profile', 'settings'];

// Screens a guest can use without an account. They read only public data; every other screen
// shows AccountNeeded instead, and the API refuses its calls without a session anyway.
const GUEST_VIEWS = ['today', 'weather', 'guide', 'recommendations', 'schemes'];

// The start screen chosen in Settings, if it is still one this user can open.
const startPath = (user) => {
  if (!user) return '/app/today';
  const { startTab } = getPreferences();
  return `/app/${tabsFor(user).includes(startTab) ? startTab : 'today'}`;
};

// Router state that brings someone back to this screen (and what they tapped) after logging in.
const returnTo = ({ pathname, state }) => ({ from: pathname, fromState: state });

function useSignOut() {
  const navigate = useNavigate();
  return async () => {
    await authApi.logout().catch(() => {});
    navigate('/');
  };
}

// Navigation bar + footer around the login, registration and dashboard pages.
// Inside the app, each screen's video guide opens by itself on the first visit.
function Shell({ user, children, appNav = false }) {
  const navigate = useNavigate();
  const { view } = useParams();
  const location = useLocation();
  const [replay, setReplay] = useState(false);
  const guided = appNav && hasTutorial(view);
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
        onGuide={guided ? () => setReplay(true) : undefined}
        onLogin={appNav && !user ? () => navigate('/login', { state: returnTo(location) }) : undefined}
        isAuthenticated={!!user}
        user={user}
      />
      <Container className="main-container" maxWidth="lg"
        sx={{ pb: appNav ? { xs: `${BOTTOM_BAR_HEIGHT + 24}px`, md: 4 } : { xs: 2.5, sm: 4 } }}>
        <Box position="relative" className="content-box">{children}</Box>
      </Container>
      {guided && <TutorialGate key={`${user?.id}-${view}`} view={view} userId={user?.id} replay={replay} onReplayEnd={() => setReplay(false)} />}
      {/* On phones the bottom bar replaces the footer; Today shows the helpline instead. */}
      <Box sx={appNav ? { display: { xs: 'none', md: 'block' } } : undefined}><Footer /></Box>
    </Box>
  );
}

function AuthPage({ mode }) {
  const navigate = useNavigate();
  const { t } = useCopy(COPY);
  const location = useLocation();
  const [error, setError] = useState('');
  const notice = location.state?.notice || '';
  // Keep where they were heading when switching between log in and sign up.
  const goTo = (path) => { setError(''); navigate(path, { state: { ...location.state, notice: undefined } }); };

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
    } catch (e) {
      setError(e.message || t('registerFailed'));
      return;
    }
    try {
      await authApi.login(userData.email, userData.password);
    } catch {
      // The account exists; only the automatic log-in failed (e.g. the connection dropped).
      navigate('/login', { state: { ...location.state, notice: t('created') } });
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

  const allowed = tabsFor(user);
  if (!allowed.includes(view) && !PAGES.includes(view)) return <Navigate to={startPath(user)} replace />;
  const go = (key, state) => navigate(`/app/${key}`, { state: { ...state, at: Date.now() } });
  const group = groupOf(view, user);
  const goGroup = (key) => go(groupsFor(user).find((g) => g.key === key).views[0]);
  const tabs = allowed.map((key) => ({ key, label: t(`tabs.${key}`) }));
  const Screen = SCREENS[view];
  const needsAccount = !user && !GUEST_VIEWS.includes(view);

  return (
    <Box display="flex" gap={4} alignItems="flex-start">
      <SideMenu user={user} active={group?.key} onGo={goGroup} />
      <Box component="main" sx={{ flex: 1, minWidth: 0 }}>
        <SubTabs group={group} view={view} onGo={go} />
        {needsAccount && (
          <AccountNeeded view={view} onRegister={() => navigate('/register', { state: returnTo(location) })}
            onLogin={() => navigate('/login', { state: returnTo(location) })} />
        )}
        {Screen && !needsAccount && <Screen go={go} user={user} state={location.state} />}
        {view === 'profile' && <Profile userDetails={user} />}
        {view === 'settings' && <Settings user={user} tabs={tabs} onLogout={signOut} />}
      </Box>
      <BottomBar active={group?.key} onGo={goGroup} />
    </Box>
  );
}

// Login/registration pages: once logged in, continue to the page the user
// originally asked for (or the dashboard).
function GuestOnly({ user, children }) {
  const location = useLocation();
  if (user) return <Navigate to={location.state?.from || startPath(user)} state={location.state?.fromState} replace />;
  return children;
}

// Guests may look around; only the personal pages go straight to the login page.
function RequireAuth({ user, children }) {
  const location = useLocation();
  const { view } = useParams();
  if (!user && PAGES.includes(view)) return <Navigate to="/login" replace state={returnTo(location)} />;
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
          <Route path="/app/:view" element={<RequireAuth user={user}><Shell user={user} appNav><Dashboard user={user} /></Shell></RequireAuth>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
      </MotionConfig>
    </ThemeProvider>
    </LanguageProvider>
  );
}

export default App;
