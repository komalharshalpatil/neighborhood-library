'use client';

import { useEffect } from 'react';
import { DataTable, Column, Modal, ModalFooter, SkeletonTable } from '@/components/ui';
import { BookForm } from './BookForm';
import { Book, AppConfig } from '@/lib/api';
import { useBooks } from '@/hooks';
import styles from './BooksTab.module.css';

interface BooksTabProps {
  appConfig: AppConfig | null;
}

export function BooksTab({ appConfig }: BooksTabProps) {
  const {
    books,
    pagination,
    isLoading,
    isOperating,
    search,
    setSearch,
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
  } = useBooks();

  useEffect(() => {
    fetchBooks();
  }, [fetchBooks]);

  const columns: Column<Book>[] = [
    { key: 'title', header: 'Title', sortable: true },
    { key: 'author', header: 'Author', sortable: true },
    { key: 'genre', header: 'Genre', render: b => b.genre || '-' },
    {
      key: 'available_copies',
      header: 'Available',
      render: b => (
        <span className={`${styles.badge} ${b.available_copies > 0 ? styles.badgeSuccess : styles.badgeDanger}`}>
          {b.available_copies}/{b.total_copies}
        </span>
      ),
    },
    {
      key: 'actions',
      header: 'Actions',
      render: b => (
        <div className={styles.actions}>
          <button className={styles.btnPrimary} onClick={() => openForm(b)} disabled={isOperating}>
            Edit
          </button>
          <button className={styles.btnDanger} onClick={() => openDeleteModal(b)} disabled={isOperating}>
            Delete
          </button>
        </div>
      ),
    },
  ];

  if (isLoading && books.length === 0) {
    return <SkeletonTable rows={5} columns={5} />;
  }

  return (
    <>
      <DataTable
        columns={columns}
        data={books}
        keyExtractor={b => b.id}
        isLoading={isLoading}
        searchPlaceholder="Search books..."
        searchValue={search}
        onSearchChange={setSearch}
        pagination={pagination || undefined}
        onPageChange={setOffset}
        emptyState={{
          icon: '📚',
          title: 'No books found',
          description: search ? 'Try adjusting your search' : 'Add your first book to get started',
          action: !search ? { label: '+ Add Book', onClick: () => openForm() } : undefined,
        }}
        actions={
          <button className={styles.btnPrimary} onClick={() => openForm()} disabled={isOperating}>
            + Add Book
          </button>
        }
      />

      <BookForm
        isOpen={showForm}
        onClose={closeForm}
        onSubmit={handleSubmit}
        book={editBook}
        appConfig={appConfig}
      />

      <Modal
        isOpen={!!deleteBook}
        onClose={closeDeleteModal}
        title={canDelete ? 'Confirm Delete' : 'Cannot Delete'}
        size="small"
        footer={
          canDelete ? (
            <ModalFooter
              onCancel={closeDeleteModal}
              onConfirm={confirmDelete}
              confirmText="Delete"
              confirmVariant="danger"
              isLoading={isDeleting}
              isDisabled={isCheckingDelete}
            />
          ) : (
            <div className={styles.footerActions}>
              <button className={styles.btnPrimary} onClick={closeDeleteModal}>
                OK
              </button>
            </div>
          )
        }
      >
        {isCheckingDelete ? (
          <p>Checking...</p>
        ) : canDelete ? (
          <>
            <p>Are you sure you want to delete &quot;{deleteBook?.title}&quot;?</p>
            <p className={styles.deleteWarning}>This action cannot be undone.</p>
          </>
        ) : (
          <>
            <p>&quot;{deleteBook?.title}&quot; cannot be deleted.</p>
            <p className={styles.deleteError}>{deleteMessage}</p>
          </>
        )}
      </Modal>
    </>
  );
}
