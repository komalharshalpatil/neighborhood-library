'use client';

import { useState, useCallback, useEffect } from 'react';
import { Book, BookInput, booksApi, PaginationInfo } from '@/lib/api';
import { PAGINATION } from '@/lib/constants';
import toast from 'react-hot-toast';

interface UseBookReturn {
  // Data
  books: Book[];
  pagination: PaginationInfo | null;
  isLoading: boolean;
  isOperating: boolean; // True when any API operation is in progress
  
  // Search & pagination
  search: string;
  setSearch: (value: string) => void;
  offset: number;
  setOffset: (value: number) => void;
  
  // Form modal
  showForm: boolean;
  editBook: Book | null;
  openForm: (book?: Book) => void;
  closeForm: () => void;
  
  // Delete modal
  deleteBook: Book | null;
  canDelete: boolean;
  deleteMessage: string;
  isCheckingDelete: boolean;
  isDeleting: boolean;
  openDeleteModal: (book: Book) => Promise<void>;
  closeDeleteModal: () => void;
  confirmDelete: () => Promise<void>;
  
  // Actions
  handleSubmit: (data: BookInput) => Promise<void>;
  fetchBooks: () => Promise<void>;
}

export function useBooks(): UseBookReturn {
  const [books, setBooks] = useState<Book[]>([]);
  const [pagination, setPagination] = useState<PaginationInfo | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearchValue] = useState('');
  const [offset, setOffset] = useState(0);
  
  const [showForm, setShowForm] = useState(false);
  const [editBook, setEditBook] = useState<Book | null>(null);
  const [deleteBook, setDeleteBook] = useState<Book | null>(null);
  const [canDelete, setCanDelete] = useState(true);
  const [deleteMessage, setDeleteMessage] = useState('');
  const [isCheckingDelete, setIsCheckingDelete] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Computed: true when any operation is in progress
  const isOperating = isCheckingDelete || isDeleting || isSubmitting;

  const fetchBooks = useCallback(async () => {
    setIsLoading(true);
    try {
      const response = await booksApi.getAll({
        limit: PAGINATION.DEFAULT_PAGE_SIZE,
        offset,
        search: search || undefined,
      });
      setBooks(response.data);
      setPagination(response.pagination);
    } catch (e) {
      toast.error(e instanceof Error ? e.message : 'Failed to load books');
    } finally {
      setIsLoading(false);
    }
  }, [offset, search]);

  // Auto-fetch when search or offset changes
  useEffect(() => {
    fetchBooks();
  }, [fetchBooks]);

  const setSearch = useCallback((value: string) => {
    setSearchValue(value);
    setOffset(0); // Reset to first page on search
  }, []);

  const openForm = useCallback((book?: Book) => {
    setEditBook(book || null);
    setShowForm(true);
  }, []);

  const closeForm = useCallback(() => {
    setShowForm(false);
    setEditBook(null);
  }, []);

  const handleSubmit = useCallback(async (data: BookInput) => {
    setIsSubmitting(true);
    try {
      if (editBook) {
        await booksApi.update(editBook.id, data);
        toast.success('Book updated successfully');
      } else {
        await booksApi.create(data);
        toast.success('Book added successfully');
      }
      fetchBooks();
    } finally {
      setIsSubmitting(false);
    }
  }, [editBook, fetchBooks]);

  const openDeleteModal = useCallback(async (book: Book) => {
    setDeleteBook(book);
    setIsCheckingDelete(true);
    try {
      const result = await booksApi.canDelete(book.id);
      setCanDelete(result.can_delete);
      setDeleteMessage(result.message || '');
    } catch {
      setCanDelete(false);
      setDeleteMessage('Error checking delete status');
    } finally {
      setIsCheckingDelete(false);
    }
  }, []);

  const closeDeleteModal = useCallback(() => {
    setDeleteBook(null);
    setCanDelete(true);
    setDeleteMessage('');
  }, []);

  const confirmDelete = useCallback(async () => {
    if (!deleteBook || !canDelete) return;
    setIsDeleting(true);
    try {
      await booksApi.delete(deleteBook.id);
      toast.success('Book deleted successfully');
      closeDeleteModal();
      fetchBooks();
    } catch (e: unknown) {
      toast.error(e instanceof Error ? e.message : 'Error deleting book');
    } finally {
      setIsDeleting(false);
    }
  }, [deleteBook, canDelete, closeDeleteModal, fetchBooks]);

  return {
    books,
    pagination,
    isLoading,
    isOperating,
    search,
    setSearch,
    offset,
    setOffset,
    showForm,
    editBook,
    openForm,
    closeForm,
    deleteBook,
    canDelete,
    deleteMessage,
    isCheckingDelete,
    isDeleting,
    openDeleteModal,
    closeDeleteModal,
    confirmDelete,
    handleSubmit,
    fetchBooks,
  };
}
