import { API_ENDPOINTS } from './constants';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || '';

async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}/api${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.error || 'API Error');
  }
  return res.json();
}

// Pagination types
export interface PaginationParams {
  limit?: number;
  offset?: number;
  search?: string;
}

export interface PaginationInfo {
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
}

export interface PaginatedResponse<T> {
  data: T[];
  pagination: PaginationInfo;
}

function buildQueryString(params: PaginationParams): string {
  const query = new URLSearchParams();
  if (params.limit) query.set('limit', params.limit.toString());
  if (params.offset) query.set('offset', params.offset.toString());
  if (params.search) query.set('search', params.search);
  const str = query.toString();
  return str ? `?${str}` : '';
}

// Config API
export const configApi = {
  get: () => fetchApi<AppConfig>(API_ENDPOINTS.CONFIG),
};

// Books API
export const booksApi = {
  getAll: (params: PaginationParams = {}) => 
    fetchApi<PaginatedResponse<Book>>(`${API_ENDPOINTS.BOOKS.BASE}${buildQueryString(params)}`),
  getById: (id: number) =>
    fetchApi<Book>(API_ENDPOINTS.BOOKS.BY_ID(id)),
  create: (data: BookInput) => 
    fetchApi<Book>(API_ENDPOINTS.BOOKS.BASE, { method: 'POST', body: JSON.stringify(data) }),
  update: (id: number, data: Partial<BookInput>) => 
    fetchApi<Book>(API_ENDPOINTS.BOOKS.BY_ID(id), { method: 'PUT', body: JSON.stringify(data) }),
  delete: (id: number) => 
    fetchApi<void>(API_ENDPOINTS.BOOKS.BY_ID(id), { method: 'DELETE' }),
  canDelete: (id: number) => 
    fetchApi<CanDeleteResponse>(API_ENDPOINTS.BOOKS.CAN_DELETE(id)),
};

// Members API
export const membersApi = {
  getAll: (params: PaginationParams = {}) => 
    fetchApi<PaginatedResponse<Member>>(`${API_ENDPOINTS.MEMBERS.BASE}${buildQueryString(params)}`),
  getById: (id: number) =>
    fetchApi<Member>(API_ENDPOINTS.MEMBERS.BY_ID(id)),
  create: (data: MemberInput) => 
    fetchApi<Member>(API_ENDPOINTS.MEMBERS.BASE, { method: 'POST', body: JSON.stringify(data) }),
  update: (id: number, data: Partial<MemberInput>) => 
    fetchApi<Member>(API_ENDPOINTS.MEMBERS.BY_ID(id), { method: 'PUT', body: JSON.stringify(data) }),
  delete: (id: number) => 
    fetchApi<void>(API_ENDPOINTS.MEMBERS.BY_ID(id), { method: 'DELETE' }),
  canDelete: (id: number) => 
    fetchApi<CanDeleteResponse>(API_ENDPOINTS.MEMBERS.CAN_DELETE(id)),
};

// Borrowing API
export const borrowingApi = {
  borrow: async (data: { book_id: number; member_id: number }): Promise<BorrowResponse> => {
    const res = await fetch(`${API_BASE}/api${API_ENDPOINTS.BORROWING.BORROW}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return res.json();
  },
  return: (data: { book_id: number; member_id: number }) => 
    fetchApi<void>(API_ENDPOINTS.BORROWING.RETURN, { method: 'POST', body: JSON.stringify(data) }),
  getBorrowed: (params: PaginationParams = {}) => 
    fetchApi<PaginatedResponse<Borrowing>>(`${API_ENDPOINTS.BORROWING.BORROWED}${buildQueryString(params)}`),
  getOverdue: (params: PaginationParams = {}) => 
    fetchApi<PaginatedResponse<Borrowing>>(`${API_ENDPOINTS.BORROWING.OVERDUE}${buildQueryString(params)}`),
};

// Types
export interface Book {
  id: number;
  title: string;
  author: string;
  isbn?: string;
  publisher?: string;
  publication_year?: number;
  genre?: string;
  total_copies: number;
  available_copies: number;
}

export interface BookInput {
  title: string;
  author: string;
  isbn?: string;
  publisher?: string;
  publication_year?: number;
  genre?: string;
  total_copies?: number;
}

export interface Member {
  id: number;
  name: string;
  email: string;
  phone?: string;
  address?: string;
  membership_date: string;
  is_active: boolean;
}

export interface MemberInput {
  name: string;
  email: string;
  phone?: string;
  address?: string;
}

export interface Borrowing {
  id: number;
  book_id: number;
  member_id: number;
  borrow_date: string;
  due_date: string;
  return_date?: string;
  status: 'borrowed' | 'returned' | 'overdue';
  fine_amount: number;
  title?: string;
  author?: string;
  member_name?: string;
  is_overdue?: boolean;
  days_overdue?: number;
  calculated_fine?: string | number;
}

export interface AppConfig {
  LOAN_PERIOD_DAYS: number;
  FINE_PER_DAY: number;
  MAX_BOOKS_PER_MEMBER: number;
  DEFAULT_TOTAL_COPIES: number;
  MAX_TOTAL_COPIES: number;
}

export interface CanDeleteResponse {
  can_delete: boolean;
  message: string | null;
}

export interface BorrowResponse {
  success: boolean;
  message?: string;
  data?: Borrowing;
}
