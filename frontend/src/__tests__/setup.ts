/** Test setup file */
import { vi, afterEach } from 'vitest'
import '@testing-library/jest-dom/vitest'

// Node 25+ は globalThis に localStorage/sessionStorage を持つ（--localstorage-file 未指定だと値は undefined）。
// vitest 1.x は global に既にあるキーを jsdom から写さないため、jsdom の Storage で上書きする。
const jsdomWindow = (globalThis as { jsdom?: { window: Window } }).jsdom?.window
if (jsdomWindow) {
  for (const key of ['localStorage', 'sessionStorage'] as const) {
    Object.defineProperty(globalThis, key, {
      configurable: true,
      writable: true,
      value: jsdomWindow[key],
    })
  }
}

// Mock CSS modules
const mockCSSModule = new Proxy(
  {},
  {
    get: (_, prop) => (typeof prop === 'string' ? prop : undefined),
  }
)

// Global mocks for CSS modules
vi.mock('*.module.css', () => mockCSSModule)

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation((query) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
})

// Mock ResizeObserver
class ResizeObserverMock {
  observe = vi.fn()
  unobserve = vi.fn()
  disconnect = vi.fn()
}

Object.defineProperty(window, 'ResizeObserver', {
  writable: true,
  value: ResizeObserverMock,
})

// Cleanup after each test
afterEach(() => {
  vi.clearAllMocks()
})
