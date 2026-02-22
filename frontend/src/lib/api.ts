const API_BASE = process.env.NEXT_PUBLIC_API_URL || '';

async function fetchApi(endpoint: string, options?: RequestInit) {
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

// Config API
export const configApi = {
  get: () => fetchApi('/config'),
};

// Books API
export const booksApi = {
  getAll: (search?: string) => fetchApi(`/books${search ? `?search=${search}` : ''}`),
  create: (data: BookInput) => fetchApi('/books', { method: 'POST', body: JSON.stringify(data) }),
  update: (id: number, data: Partial<BookInput>) => fetchApi(`/books/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  delete: (id: number) => fetchApi(`/books/${id}`, { method: 'DELETE' }),
  canDelete: (id: number): Promise<CanDeleteResponse> => fetchApi(`/books/${id}/can-delete`),
};

// Members API
export const membersApi = {
  getAll: (search?: string) => fetchApi(`/members${search ? `?search=${search}` : ''}`),
  create: (data: MemberInput) => fetchApi('/members', { method: 'POST', body: JSON.stringify(data) }),
  update: (id: number, data: Partial<MemberInput>) => fetchApi(`/members/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  delete: (id: number) => fetchApi(`/members/${id}`, { method: 'DELETE' }),
  canDelete: (id: number): Promise<CanDeleteResponse> => fetchApi(`/members/${id}/can-delete`),
};

// Borrowing API
export const borrowingApi = {
  borrow: async (data: { book_id: number; member_id: number }): Promise<BorrowResponse> => {
    const res = await fetch(`${API_BASE}/api/borrow`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return res.json();
  },
  return: (data: { book_id: number; member_id: number }) => 
    fetchApi('/return', { method: 'POST', body: JSON.stringify(data) }),
  getBorrowed: () => fetchApi('/borrowed'),
  getOverdue: () => fetchApi('/overdue'),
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
