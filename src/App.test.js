import React from 'react';
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from './App';
import { authApi, onSessionChange } from './Components/services/api';
import { savePreferences } from './Components/services/preferences';

// Screens are tested on their own; here they are stubs so routing can be checked quickly.
const stub = (name) => () => <div>{`screen:${name}`}</div>;
jest.mock('./Components/dashboard/WeatherCard', () => stub('weather'));
jest.mock('./Components/dashboard/TodayScreen', () => ({ onGo }) => (
  <button type="button" onClick={() => onGo('weather')}>screen:today</button>
));
jest.mock('./Components/dashboard/CropSelection', () => stub('crops'));
jest.mock('./Components/dashboard/CropRecommendation', () => stub('recommendations'));
jest.mock('./Components/risk_management/IssuesScreen', () => ({ onAsk }) => (
  <button type="button" onClick={() => onAsk('What to do about locusts?')}>screen:issues</button>
));
jest.mock('./Components/collaboration/KisaanAssistant', () => ({ initialQuestion }) => <div>{`screen:assistant ${initialQuestion || ''}`}</div>);
jest.mock('./Components/ecommerce/GovernmentSchemes', () => stub('schemes'));
jest.mock('./Components/ecommerce/InventoryManagement', () => stub('inventory'));
jest.mock('./Components/ecommerce/Forum', () => stub('forum'));
jest.mock('./Components/admin/AdminPanel', () => stub('admin'));
jest.mock('./Components/auth/Profile', () => stub('profile'));
jest.mock('./Components/auth/Settings', () => stub('settings'));
jest.mock('./Components/tutorial/TutorialGate', () => ({ view, replay, userId }) => <div>{`guide:${view}:${userId}:${replay}`}</div>);
jest.mock('./Components/landing/HomePage', () => stub('home'));
jest.mock('./Components/auth/Login', () => stub('login'));
jest.mock('./Components/auth/Registration', () => ({ onRegister }) => (
  <button type="button" onClick={() => onRegister({ email: 'a@b.in', password: 'pw' })}>screen:register</button>
));

let sessionListener;
jest.mock('./Components/services/api', () => ({
  authApi: { restore: jest.fn(), logout: jest.fn(), login: jest.fn(), register: jest.fn() },
  onSessionChange: jest.fn(),
}));

const USER = { id: 'u1', username: 'Ram', email: 'ram@example.com', role: 'user', userType: 'Farmer' };

function start(path, user) {
  onSessionChange.mockImplementation((fn) => { sessionListener = fn; return () => {}; });
  authApi.restore.mockImplementation(async () => { if (user) sessionListener(user); return user; });
  authApi.logout.mockImplementation(async () => sessionListener(null));
  return render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);
}

beforeEach(() => { jest.clearAllMocks(); window.localStorage.clear(); window.localStorage.setItem('ak-lang', 'en'); });

it('sends signed-out visitors to the login page for personal pages', async () => {
  start('/app/profile', null);
  expect(await screen.findByText('screen:login')).toBeInTheDocument();
});

it('guests can open the free screens without an account', async () => {
  start('/app', null);
  fireEvent.click(await screen.findByText('screen:today'));
  expect(await screen.findByText('screen:weather')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Log in' })).toBeInTheDocument();
});

it.each(['crops', 'inventory', 'assistant', 'issues', 'forum'])('guests are asked for an account on %s', async (view) => {
  start(`/app/${view}`, null);
  expect(await screen.findByText('Create a free account to use this')).toBeInTheDocument();
  expect(screen.queryByText(new RegExp(`screen:${view}`))).toBeNull();
});

it('guests cannot open the admin screen', async () => {
  start('/app/admin', null);
  expect(await screen.findByText('screen:today')).toBeInTheDocument();
});

it('signing up logs in and returns to the screen the guest wanted', async () => {
  authApi.register.mockResolvedValue({});
  authApi.login.mockImplementation(async () => sessionListener(USER));
  start('/app/forum', null);
  fireEvent.click(await screen.findByRole('button', { name: 'Create free account' }));
  fireEvent.click(await screen.findByText('screen:register'));
  expect(await screen.findByText('screen:forum')).toBeInTheDocument();
  expect(authApi.login).toHaveBeenCalledWith('a@b.in', 'pw');
});

it('falls back to the login page if the automatic log-in fails', async () => {
  authApi.register.mockResolvedValue({});
  authApi.login.mockRejectedValue(new Error('offline'));
  start('/register', null);
  fireEvent.click(await screen.findByText('screen:register'));
  expect(await screen.findByText('Account created. Please log in.')).toBeInTheDocument();
  expect(screen.getByText('screen:login')).toBeInTheDocument();
});

it('opens the Today screen by default after sign-in', async () => {
  start('/app', USER);
  expect(await screen.findByText('screen:today')).toBeInTheDocument();
});

it('bottom bar and side menu switch between the five places', async () => {
  start('/app/today', USER);
  await screen.findByText('screen:today');
  const bottom = screen.getByRole('navigation', { name: 'Quick menu' });
  fireEvent.click(within(bottom).getByRole('button', { name: /My farm/ }));
  expect(await screen.findByText('screen:crops')).toBeInTheDocument();
  // Groups with several screens show sub-tabs.
  fireEvent.click(screen.getByRole('tab', { name: 'My stock' }));
  expect(await screen.findByText('screen:inventory')).toBeInTheDocument();
  fireEvent.click(within(bottom).getByRole('button', { name: /Help/ }));
  expect(await screen.findByText('screen:issues')).toBeInTheDocument();
  fireEvent.click(within(bottom).getByRole('button', { name: /Kisaan AI/ }));
  expect(await screen.findByText(/screen:assistant/)).toBeInTheDocument();
  expect(within(bottom).getByRole('button', { name: /Kisaan AI/ })).toHaveAttribute('aria-current', 'page');
});

it('Today hands off to the full weather screen', async () => {
  start('/app/today', USER);
  fireEvent.click(await screen.findByText('screen:today'));
  expect(await screen.findByText('screen:weather')).toBeInTheDocument();
});

it('honours the start screen chosen in Settings', async () => {
  savePreferences({ startTab: 'forum' });
  start('/app', USER);
  expect(await screen.findByText('screen:forum')).toBeInTheDocument();
});

it('ignores a start screen the user cannot open', async () => {
  savePreferences({ startTab: 'admin' });
  start('/app', USER);
  expect(await screen.findByText('screen:today')).toBeInTheDocument();
});

it('renders profile and settings pages', async () => {
  start('/app/settings', USER);
  expect(await screen.findByText('screen:settings')).toBeInTheDocument();
});

it('shows the admin menu entry only to admins', async () => {
  const { unmount } = start('/app/weather', USER);
  await screen.findByText('screen:weather');
  expect(screen.queryByRole('button', { name: /^Admin$/ })).toBeNull();
  unmount();
  start('/app/admin', { ...USER, role: 'admin' });
  expect(await screen.findByText('screen:admin')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: /^Admin$/ })).toBeInTheDocument();
});

it('non-admins asking for the admin screen are redirected', async () => {
  start('/app/admin', USER);
  expect(await screen.findByText('screen:today')).toBeInTheDocument();
});

it('account menu navigates and signs out', async () => {
  start('/app/weather', USER);
  await screen.findByText('screen:weather');
  fireEvent.click(screen.getByLabelText('Open account menu'));
  fireEvent.click(screen.getByRole('menuitem', { name: /My profile/ }));
  expect(await screen.findByText('screen:profile')).toBeInTheDocument();
  fireEvent.click(screen.getByLabelText('Open account menu'));
  fireEvent.click(screen.getByRole('menuitem', { name: /Sign out/ }));
  await waitFor(() => expect(authApi.logout).toHaveBeenCalled());
  expect(await screen.findByText('screen:home')).toBeInTheDocument();
});

it('shows Hindi menu labels when the app is in Hindi', async () => {
  window.localStorage.setItem('ak-lang', 'hi');
  start('/app/weather', USER);
  await screen.findByText('screen:weather');
  expect(screen.getByRole('tab', { name: 'मौसम' })).toBeInTheDocument();
  const bottom = screen.getByRole('navigation', { name: 'नीचे का मेन्यू' });
  expect(within(bottom).getByRole('button', { name: /किसान AI/ })).toBeInTheDocument();
  expect(within(bottom).getByRole('button', { name: /मेरा खेत/ })).toBeInTheDocument();
});

it('"Ask Kisaan AI" on the Issues screen opens the assistant with the question', async () => {
  start('/app/issues', USER);
  fireEvent.click(await screen.findByText('screen:issues'));
  expect(await screen.findByText('screen:assistant What to do about locusts?')).toBeInTheDocument();
});

it('every farmer screen has its video guide, and the top bar replays it', async () => {
  start('/app/weather', USER);
  expect(await screen.findByText('guide:weather:u1:false')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Watch the video guide for this page' }));
  expect(screen.getByText('guide:weather:u1:true')).toBeInTheDocument();
});

it('the admin and login screens have no video guide', async () => {
  const { unmount } = start('/app/admin', { ...USER, role: 'admin' });
  await screen.findByText('screen:admin');
  expect(screen.queryByText(/^guide:/)).toBeNull();
  expect(screen.queryByRole('button', { name: /video guide/ })).toBeNull();
  unmount();
  start('/login', null);
  await screen.findByText('screen:login');
  expect(screen.queryByText(/^guide:/)).toBeNull();
});
