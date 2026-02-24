'use client';

import { useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Modal, ModalFooter } from '@/components/ui';
import { Book, BookInput, AppConfig } from '@/lib/api';
import { bookFormSchema, BookFormData, validateBookForm } from '@/lib/schemas';
import styles from './BookForm.module.css';

interface BookFormProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: BookInput) => Promise<void>;
  book?: Book | null;
  appConfig: AppConfig | null;
}

export function BookForm({ isOpen, onClose, onSubmit, book, appConfig }: BookFormProps) {
  const defaultCopies = appConfig?.DEFAULT_TOTAL_COPIES || 1;
  const maxCopies = appConfig?.MAX_TOTAL_COPIES || 100;

  const {
    register,
    handleSubmit,
    reset,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<BookFormData>({
    resolver: zodResolver(bookFormSchema),
    defaultValues: {
      title: '',
      author: '',
      isbn: '',
      publisher: '',
      publication_year: '',
      genre: '',
      total_copies: String(defaultCopies),
    },
  });

  useEffect(() => {
    if (isOpen) {
      if (book) {
        reset({
          title: book.title,
          author: book.author,
          isbn: book.isbn || '',
          publisher: book.publisher || '',
          publication_year: book.publication_year?.toString() || '',
          genre: book.genre || '',
          total_copies: String(book.total_copies),
        });
      } else {
        reset({
          title: '',
          author: '',
          isbn: '',
          publisher: '',
          publication_year: '',
          genre: '',
          total_copies: String(defaultCopies),
        });
      }
    }
  }, [isOpen, book, reset, defaultCopies]);

  const onFormSubmit = async (data: BookFormData) => {
    // Additional validation
    const validation = validateBookForm(data, maxCopies);
    if (!validation.valid) {
      Object.entries(validation.errors).forEach(([field, message]) => {
        setError(field as keyof BookFormData, { message });
      });
      return;
    }

    try {
      await onSubmit({
        title: data.title.trim(),
        author: data.author.trim(),
        isbn: data.isbn?.trim() || undefined,
        publisher: data.publisher?.trim() || undefined,
        publication_year: data.publication_year ? parseInt(data.publication_year) : undefined,
        genre: data.genre?.trim() || undefined,
        total_copies: typeof data.total_copies === 'string' ? parseInt(data.total_copies) : data.total_copies,
      });
      onClose();
    } catch (e: unknown) {
      setError('root', { message: e instanceof Error ? e.message : 'Error saving book' });
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={book ? 'Edit Book' : 'Add Book'}
      footer={
        <ModalFooter
          onCancel={onClose}
          onConfirm={handleSubmit(onFormSubmit)}
          confirmText="Save"
          isLoading={isSubmitting}
        />
      }
    >
      {errors.root && <div className={styles.error}>{errors.root.message}</div>}

      <form onSubmit={handleSubmit(onFormSubmit)}>
        <div className={styles.formGroup}>
          <label className={styles.label}>Title *</label>
          <input
            {...register('title')}
            className={`${styles.input} ${errors.title ? styles.inputError : ''}`}
            disabled={isSubmitting}
          />
          {errors.title && <span className={styles.fieldError}>{errors.title.message}</span>}
        </div>

        <div className={styles.formGroup}>
          <label className={styles.label}>Author *</label>
          <input
            {...register('author')}
            className={`${styles.input} ${errors.author ? styles.inputError : ''}`}
            disabled={isSubmitting}
          />
          {errors.author && <span className={styles.fieldError}>{errors.author.message}</span>}
        </div>

        <div className={styles.formGroup}>
          <label className={styles.label}>ISBN</label>
          <input
            {...register('isbn')}
            className={`${styles.input} ${errors.isbn ? styles.inputError : ''}`}
            placeholder="e.g., 978-0-123456-78-9"
            disabled={isSubmitting}
          />
          {errors.isbn && <span className={styles.fieldError}>{errors.isbn.message}</span>}
        </div>

        <div className={styles.formGroup}>
          <label className={styles.label}>Genre</label>
          <input
            {...register('genre')}
            className={styles.input}
            disabled={isSubmitting}
          />
        </div>

        <div className={styles.formGroup}>
          <label className={styles.label}>Publication Year</label>
          <input
            type="number"
            {...register('publication_year')}
            className={`${styles.input} ${errors.publication_year ? styles.inputError : ''}`}
            placeholder="e.g., 2020"
            disabled={isSubmitting}
          />
          {errors.publication_year && (
            <span className={styles.fieldError}>{errors.publication_year.message}</span>
          )}
        </div>

        <div className={styles.formGroup}>
          <label className={styles.label}>Total Copies * (max: {maxCopies})</label>
          <input
            type="number"
            min="1"
            max={maxCopies}
            {...register('total_copies')}
            className={`${styles.input} ${errors.total_copies ? styles.inputError : ''}`}
            disabled={isSubmitting}
          />
          {errors.total_copies && <span className={styles.fieldError}>{errors.total_copies.message}</span>}
        </div>
      </form>
    </Modal>
  );
}
