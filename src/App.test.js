import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from './App';
import { authApi, onSessionChange } from './Components/services/api';
import { savePreferences } from './Components/services/preferences';

// Screens are tested on their own; here they are stubs so routing can be checked quickly.
const stub = (name) => () => <div>{`screen:${name}`}</div>;
jest.mock('./Components/dashboard/WeatherCard', () => stub('weather'));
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
jest.mock('./Components/landing/HomePage', () => stub('home'));
jest.mock('./Components/auth/Login', () => stub('login'));
jest.mock('./Components/auth/Registration', () => stub('register'));

let sessionListener;
jest.mock('./Components/services/api', () => ({
  authApi: { restore: jest.fn(), logout: jest.fn(), login: jest.fn(), register: jest.fn() },
  onSessionChange: jest.fn(),
}));

const USER = { username: 'Ram', email: 'ram@example.com', role: 'user', userType: 'Farmer' };

function start(path, user) {
  onSessionChange.mockImplementation((fn) => { sessionListener = fn; return () => {}; });
  authApi.restore.mockImplementation(async () => { if (user) sessionListener(user); return user; });
  authApi.logout.mockImplementation(async () => sessionListener(null));
  return render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);
}

beforeEach(() => { jest.clearAllMocks(); window.localStorage.clear(); window.localStorage.setItem('ak-lang', 'en'); });

it('sends signed-out visitors to the login page', async () => {
  start('/app/profile', null);
  expect(await screen.findByText('screen:login')).toBeInTheDocument();
});

it('opens the weather screen by default after sign-in', async () => {
  start('/app', USER);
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
  expect(await screen.findByText('screen:weather')).toBeInTheDocument();
});

it('renders profile and settings pages', async () => {
  start('/app/settings', USER);
  expect(await screen.findByText('screen:settings')).toBeInTheDocument();
});

it('shows the admin tab only to admins', async () => {
  const { unmount } = start('/app/weather', USER);
  await screen.findByText('screen:weather');
  expect(screen.queryByRole('tab', { name: /Admin/ })).toBeNull();
  unmount();
  start('/app/admin', { ...USER, role: 'admin' });
  expect(await screen.findByText('screen:admin')).toBeInTheDocument();
  expect(screen.getByRole('tab', { name: /Admin/ })).toBeInTheDocument();
});

it('non-admins asking for the admin screen are redirected', async () => {
  start('/app/admin', USER);
  expect(await screen.findByText('screen:weather')).toBeInTheDocument();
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

it('shows Hindi tab labels when the app is in Hindi', async () => {
  window.localStorage.setItem('ak-lang', 'hi');
  start('/app/weather', USER);
  await screen.findByText('screen:weather');
  expect(screen.getByRole('tab', { name: /मौसम/ })).toBeInTheDocument();
  expect(screen.getByRole('tab', { name: /किसान AI/ })).toBeInTheDocument();
});

it('"Ask Kisaan AI" on the Issues screen opens the assistant with the question', async () => {
  start('/app/issues', USER);
  fireEvent.click(await screen.findByText('screen:issues'));
  expect(await screen.findByText('screen:assistant What to do about locusts?')).toBeInTheDocument();
});
