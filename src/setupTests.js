// jest-dom adds DOM matchers such as toBeInTheDocument().
import '@testing-library/jest-dom';

// Browser APIs that jsdom does not implement but the app uses
// (framer-motion's whileInView, MUI's useMediaQuery, chat auto-scroll).
class NoopIntersectionObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
  takeRecords() { return []; }
}
if (!window.IntersectionObserver) window.IntersectionObserver = NoopIntersectionObserver;

if (!window.matchMedia) {
  window.matchMedia = (query) => ({
    matches: false, media: query, onchange: null,
    addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent() { return false; },
  });
}

if (!window.HTMLElement.prototype.scrollIntoView) window.HTMLElement.prototype.scrollIntoView = () => {};

// react-router 7 needs these; the browser has them, Jest's simulated one does not.
import { TextDecoder, TextEncoder } from 'util';
Object.assign(global, { TextDecoder, TextEncoder });
