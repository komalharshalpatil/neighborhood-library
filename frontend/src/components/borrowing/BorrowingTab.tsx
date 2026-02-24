'use client';

import { useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { DataTable, Column, Modal, ModalFooter, SkeletonTable } from '@/components/ui';
import { Borrowing, PaginationInfo } from '@/lib/api';
import { useBorrowing, useBooks, useMembers } from '@/hooks';
import { borrowFormSchema, BorrowFormData } from '@/lib/schemas';
import { formatDate } from '@/lib/utils';
import styles from './BorrowingTab.module.css';

interface BorrowingTabProps {
  borrowed: Borrowing[];
  pagination: PaginationInfo | null;
  offset: number;
  setOffset: (offset: number) => void;
  isLoading: boolean;
  onRefresh: () => void;
}

export function BorrowingTab({ 
  borrowed, 
  pagination, 
  offset, 
  setOffset, 
  isLoading, 
  onRefresh 
}: BorrowingTabProps) {
  const { books, fetchBooks } = useBooks();
  const { members, fetchMembers } = useMembers();
  
  const {
    showBorrowModal,
    isBorrowing,
    returningId,
    openBorrowModal,
    closeBorrowModal,
    handleBorrow,
    handleReturn,
  } = useBorrowing(onRefresh);

  useEffect(() => {
    fetchBooks();
    fetchMembers();
  }, [fetchBooks, fetchMembers]);

  const {
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors },
  } = useForm<BorrowFormData>({
    resolver: zodResolver(borrowFormSchema),
    defaultValues: {
      book_id: '',
      member_id: '',
    },
  });

  const watchBookId = watch('book_id');
  const watchMemberId = watch('member_id');

  const availableBooks = books.filter(b => b.available_copies > 0);
  const activeMembers = members.filter(m => m.is_active);

  const onFormSubmit = async (data: BorrowFormData) => {
    const success = await handleBorrow(parseInt(data.book_id), parseInt(data.member_id));
    if (success) {
      reset();
      closeBorrowModal();
    }
  };

  const columns: Column<Borrowing>[] = [
    { key: 'title', header: 'Book', sortable: true },
    { key: 'author', header: 'Author' },
    { key: 'member_name', header: 'Member', sortable: true },
    { key: 'borrow_date', header: 'Borrow Date', render: b => formatDate(b.borrow_date) },
    { key: 'due_date', header: 'Due Date', render: b => formatDate(b.due_date) },
    {
      key: 'status',
      header: 'Status',
      render: b => (
        <span className={`${styles.badge} ${b.is_overdue ? styles.badgeDanger : styles.badgeWarning}`}>
          {b.is_overdue ? 'Overdue' : 'Borrowed'}
        </span>
      ),
    },
    {
      key: 'fine_amount',
      header: 'Fine',
      render: b =>
        b.is_overdue ? (
          <span className={`${styles.badge} ${styles.badgeDanger}`}>
            ${Number(b.calculated_fine || 0).toFixed(2)}
          </span>
        ) : (
          <span className={`${styles.badge} ${styles.badgeSuccess}`}>$0.00</span>
        ),
    },
    {
      key: 'actions',
      header: 'Actions',
      render: b => (
        <button
          className={styles.btnSuccess}
          onClick={() => handleReturn(b.book_id, b.member_id, b.id)}
          disabled={returningId === b.id}
        >
          {returningId === b.id ? 'Returning...' : 'Return'}
        </button>
      ),
    },
  ];

  if (isLoading && borrowed.length === 0) {
    return <SkeletonTable rows={5} columns={8} />;
  }

  return (
    <>
      <DataTable
        columns={columns}
        data={borrowed}
        keyExtractor={b => b.id}
        isLoading={isLoading}
        pagination={pagination || undefined}
        onPageChange={setOffset}
        emptyState={{
          icon: '📖',
          title: 'No books currently borrowed',
          description: 'All books are available in the library',
          action: { label: '+ Borrow Book', onClick: openBorrowModal },
        }}
        actions={
          <button className={styles.btnPrimary} onClick={openBorrowModal}>
            + Borrow Book
          </button>
        }
      />

      <Modal
        isOpen={showBorrowModal}
        onClose={closeBorrowModal}
        title="Borrow a Book"
        footer={
          <ModalFooter
            onCancel={closeBorrowModal}
            onConfirm={handleSubmit(onFormSubmit)}
            confirmText="Borrow"
            isLoading={isBorrowing}
            isDisabled={!watchBookId || !watchMemberId}
          />
        }
      >
        <form onSubmit={handleSubmit(onFormSubmit)}>
          <div className={styles.formGroup}>
            <label className={styles.label}>Select Book *</label>
            <select
              {...register('book_id')}
              className={`${styles.select} ${errors.book_id ? styles.selectError : ''}`}
              disabled={isBorrowing}
            >
              <option value="">-- Select a book --</option>
              {availableBooks.map(book => (
                <option key={book.id} value={book.id}>
                  {book.title} by {book.author} ({book.available_copies} available)
                </option>
              ))}
            </select>
            {errors.book_id && <span className={styles.fieldError}>{errors.book_id.message}</span>}
          </div>

          <div className={styles.formGroup}>
            <label className={styles.label}>Select Member *</label>
            <select
              {...register('member_id')}
              className={`${styles.select} ${errors.member_id ? styles.selectError : ''}`}
              disabled={isBorrowing}
            >
              <option value="">-- Select a member --</option>
              {activeMembers.map(member => (
                <option key={member.id} value={member.id}>
                  {member.name} ({member.email})
                </option>
              ))}
            </select>
            {errors.member_id && <span className={styles.fieldError}>{errors.member_id.message}</span>}
          </div>
        </form>
      </Modal>
    </>
  );
}
