// Centralized API endpoint paths
export const API_ENDPOINTS = {
  CONFIG: '/config',
  BOOKS: {
    BASE: '/books',
    BY_ID: (id: number) => `/books/${id}`,
    CAN_DELETE: (id: number) => `/books/${id}/can-delete`,
  },
  MEMBERS: {
    BASE: '/members',
    BY_ID: (id: number) => `/members/${id}`,
    CAN_DELETE: (id: number) => `/members/${id}/can-delete`,
  },
  BORROWING: {
    BORROW: '/borrow',
    RETURN: '/return',
    BORROWED: '/borrowed',
    OVERDUE: '/overdue',
  },
} as const;

// UI Constants
export const PAGINATION = {
  DEFAULT_PAGE_SIZE: 10,
  PAGE_SIZE_OPTIONS: [5, 10, 25, 50],
} as const;
