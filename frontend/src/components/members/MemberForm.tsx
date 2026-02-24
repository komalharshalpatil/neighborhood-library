'use client';

import { useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Modal, ModalFooter } from '@/components/ui';
import { Member, MemberInput } from '@/lib/api';
import { memberSchema, MemberFormData, validateMemberForm } from '@/lib/schemas';
import styles from './MemberForm.module.css';

interface MemberFormProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: MemberInput) => Promise<void>;
  member?: Member | null;
}

export function MemberForm({ isOpen, onClose, onSubmit, member }: MemberFormProps) {
  const {
    register,
    handleSubmit,
    reset,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<MemberFormData>({
    resolver: zodResolver(memberSchema),
    defaultValues: {
      name: '',
      email: '',
      phone: '',
      address: '',
    },
  });

  useEffect(() => {
    if (isOpen) {
      if (member) {
        reset({
          name: member.name,
          email: member.email,
          phone: member.phone || '',
          address: member.address || '',
        });
      } else {
        reset({
          name: '',
          email: '',
          phone: '',
          address: '',
        });
      }
    }
  }, [isOpen, member, reset]);

  const onFormSubmit = async (data: MemberFormData) => {
    // Additional validation for phone
    const validation = validateMemberForm(data);
    if (!validation.valid) {
      Object.entries(validation.errors).forEach(([field, message]) => {
        setError(field as keyof MemberFormData, { message });
      });
      return;
    }

    try {
      await onSubmit({
        name: data.name.trim(),
        email: data.email.trim().toLowerCase(),
        phone: data.phone?.trim() || undefined,
        address: data.address?.trim() || undefined,
      });
      onClose();
    } catch (e: unknown) {
      setError('root', { message: e instanceof Error ? e.message : 'Error saving member' });
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={member ? 'Edit Member' : 'Add Member'}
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
          <label className={styles.label}>Name *</label>
          <input
            {...register('name')}
            className={`${styles.input} ${errors.name ? styles.inputError : ''}`}
            disabled={isSubmitting}
          />
          {errors.name && <span className={styles.fieldError}>{errors.name.message}</span>}
        </div>

        <div className={styles.formGroup}>
          <label className={styles.label}>Email *</label>
          <input
            type="email"
            {...register('email')}
            className={`${styles.input} ${errors.email ? styles.inputError : ''}`}
            placeholder="example@email.com"
            disabled={isSubmitting}
          />
          {errors.email && <span className={styles.fieldError}>{errors.email.message}</span>}
        </div>

        <div className={styles.formGroup}>
          <label className={styles.label}>Phone</label>
          <input
            {...register('phone')}
            className={`${styles.input} ${errors.phone ? styles.inputError : ''}`}
            placeholder="e.g., 555-123-4567"
            disabled={isSubmitting}
          />
          {errors.phone && <span className={styles.fieldError}>{errors.phone.message}</span>}
        </div>

        <div className={styles.formGroup}>
          <label className={styles.label}>Address</label>
          <input
            {...register('address')}
            className={styles.input}
            disabled={isSubmitting}
          />
        </div>
      </form>
    </Modal>
  );
}
