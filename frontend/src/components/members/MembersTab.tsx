'use client';

import { useEffect } from 'react';
import { DataTable, Column, Modal, ModalFooter, SkeletonTable } from '@/components/ui';
import { MemberForm } from './MemberForm';
import { Member } from '@/lib/api';
import { useMembers } from '@/hooks';
import styles from './MembersTab.module.css';

export function MembersTab() {
  const {
    members,
    pagination,
    isLoading,
    isOperating,
    search,
    setSearch,
    setOffset,
    showForm,
    editMember,
    openForm,
    closeForm,
    deleteMember,
    canDelete,
    deleteMessage,
    isCheckingDelete,
    isDeleting,
    openDeleteModal,
    closeDeleteModal,
    confirmDelete,
    handleSubmit,
    fetchMembers,
  } = useMembers();

  useEffect(() => {
    fetchMembers();
  }, [fetchMembers]);

  const columns: Column<Member>[] = [
    { key: 'name', header: 'Name', sortable: true },
    { key: 'email', header: 'Email', sortable: true },
    { key: 'phone', header: 'Phone', render: m => m.phone || '-' },
    {
      key: 'is_active',
      header: 'Status',
      render: m => (
        <span className={`${styles.badge} ${m.is_active ? styles.badgeSuccess : styles.badgeDanger}`}>
          {m.is_active ? 'Active' : 'Inactive'}
        </span>
      ),
    },
    {
      key: 'actions',
      header: 'Actions',
      render: m => (
        <div className={styles.actions}>
          <button className={styles.btnPrimary} onClick={() => openForm(m)} disabled={isOperating}>
            Edit
          </button>
          <button className={styles.btnDanger} onClick={() => openDeleteModal(m)} disabled={isOperating}>
            Delete
          </button>
        </div>
      ),
    },
  ];

  if (isLoading && members.length === 0) {
    return <SkeletonTable rows={5} columns={5} />;
  }

  return (
    <>
      <DataTable
        columns={columns}
        data={members}
        keyExtractor={m => m.id}
        isLoading={isLoading}
        searchPlaceholder="Search members..."
        searchValue={search}
        onSearchChange={setSearch}
        pagination={pagination || undefined}
        onPageChange={setOffset}
        emptyState={{
          icon: '👥',
          title: 'No members found',
          description: search ? 'Try adjusting your search' : 'Add your first member to get started',
          action: !search ? { label: '+ Add Member', onClick: () => openForm() } : undefined,
        }}
        actions={
          <button className={styles.btnPrimary} onClick={() => openForm()} disabled={isOperating}>
            + Add Member
          </button>
        }
      />

      <MemberForm
        isOpen={showForm}
        onClose={closeForm}
        onSubmit={handleSubmit}
        member={editMember}
      />

      <Modal
        isOpen={!!deleteMember}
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
            <p>Are you sure you want to delete &quot;{deleteMember?.name}&quot;?</p>
            <p className={styles.deleteWarning}>This action cannot be undone.</p>
          </>
        ) : (
          <>
            <p>&quot;{deleteMember?.name}&quot; cannot be deleted.</p>
            <p className={styles.deleteError}>{deleteMessage}</p>
          </>
        )}
      </Modal>
    </>
  );
}
