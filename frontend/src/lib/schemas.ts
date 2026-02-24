import { z } from 'zod';

// Book schemas - using input types that match form fields
export const bookFormSchema = z.object({
  title: z.string().min(2, 'Title must be at least 2 characters').max(200),
  author: z.string().min(2, 'Author must be at least 2 characters').max(100),
  isbn: z.string().optional(),
  publisher: z.string().max(100).optional(),
  publication_year: z.string().optional(),
  genre: z.string().max(50).optional(),
  total_copies: z.string().or(z.number()),
});

export type BookFormData = z.infer<typeof bookFormSchema>;

// Validation function for book form
export function validateBookForm(data: BookFormData, maxCopies: number): { valid: boolean; errors: Record<string, string> } {
  const errors: Record<string, string> = {};

  if (data.isbn && !/^[\d-]{10,17}$/.test(data.isbn.replace(/\s/g, ''))) {
    errors.isbn = 'Invalid ISBN format';
  }

  if (data.publication_year) {
    const year = parseInt(data.publication_year);
    if (isNaN(year) || year < 1000 || year > new Date().getFullYear()) {
      errors.publication_year = 'Invalid publication year';
    }
  }

  const copies = typeof data.total_copies === 'string' ? parseInt(data.total_copies) : data.total_copies;
  if (isNaN(copies) || copies < 1) {
    errors.total_copies = 'Must be at least 1';
  } else if (copies > maxCopies) {
    errors.total_copies = `Cannot exceed ${maxCopies}`;
  }

  return { valid: Object.keys(errors).length === 0, errors };
}

// Member schemas
export const memberSchema = z.object({
  name: z.string().min(2, 'Name must be at least 2 characters').max(100),
  email: z.string().email('Invalid email format').max(100),
  phone: z.string().optional(),
  address: z.string().max(200).optional(),
});

export type MemberFormData = z.infer<typeof memberSchema>;

// Validation function for member phone
export function validateMemberForm(data: MemberFormData): { valid: boolean; errors: Record<string, string> } {
  const errors: Record<string, string> = {};

  if (data.phone && data.phone.trim() && !/^[\d\s\-+()]{7,20}$/.test(data.phone)) {
    errors.phone = 'Invalid phone format';
  }

  return { valid: Object.keys(errors).length === 0, errors };
}

// Borrowing schemas
export const borrowFormSchema = z.object({
  book_id: z.string().min(1, 'Please select a book'),
  member_id: z.string().min(1, 'Please select a member'),
});

export type BorrowFormData = z.infer<typeof borrowFormSchema>;
