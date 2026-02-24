'use client';

import { useState, useCallback, useEffect } from 'react';
import { Member, MemberInput, membersApi, PaginationInfo } from '@/lib/api';
import { PAGINATION } from '@/lib/constants';
import toast from 'react-hot-toast';

interface UseMembersReturn {
  // Data
  members: Member[];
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
  editMember: Member | null;
  openForm: (member?: Member) => void;
  closeForm: () => void;
  
  // Delete modal
  deleteMember: Member | null;
  canDelete: boolean;
  deleteMessage: string;
  isCheckingDelete: boolean;
  isDeleting: boolean;
  openDeleteModal: (member: Member) => Promise<void>;
  closeDeleteModal: () => void;
  confirmDelete: () => Promise<void>;
  
  // Actions
  handleSubmit: (data: MemberInput) => Promise<void>;
  fetchMembers: () => Promise<void>;
}

export function useMembers(): UseMembersReturn {
  const [members, setMembers] = useState<Member[]>([]);
  const [pagination, setPagination] = useState<PaginationInfo | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearchValue] = useState('');
  const [offset, setOffset] = useState(0);
  
  const [showForm, setShowForm] = useState(false);
  const [editMember, setEditMember] = useState<Member | null>(null);
  const [deleteMember, setDeleteMember] = useState<Member | null>(null);
  const [canDelete, setCanDelete] = useState(true);
  const [deleteMessage, setDeleteMessage] = useState('');
  const [isCheckingDelete, setIsCheckingDelete] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Computed: true when any operation is in progress
  const isOperating = isCheckingDelete || isDeleting || isSubmitting;

  const fetchMembers = useCallback(async () => {
    setIsLoading(true);
    try {
      const response = await membersApi.getAll({
        limit: PAGINATION.DEFAULT_PAGE_SIZE,
        offset,
        search: search || undefined,
      });
      setMembers(response.data);
      setPagination(response.pagination);
    } catch (e) {
      toast.error(e instanceof Error ? e.message : 'Failed to load members');
    } finally {
      setIsLoading(false);
    }
  }, [offset, search]);

  // Auto-fetch when search or offset changes
  useEffect(() => {
    fetchMembers();
  }, [fetchMembers]);

  const setSearch = useCallback((value: string) => {
    setSearchValue(value);
    setOffset(0); // Reset to first page on search
  }, []);

  const openForm = useCallback((member?: Member) => {
    setEditMember(member || null);
    setShowForm(true);
  }, []);

  const closeForm = useCallback(() => {
    setShowForm(false);
    setEditMember(null);
  }, []);

  const handleSubmit = useCallback(async (data: MemberInput) => {
    setIsSubmitting(true);
    try {
      if (editMember) {
        await membersApi.update(editMember.id, data);
        toast.success('Member updated successfully');
      } else {
        await membersApi.create(data);
        toast.success('Member added successfully');
      }
      fetchMembers();
    } finally {
      setIsSubmitting(false);
    }
  }, [editMember, fetchMembers]);

  const openDeleteModal = useCallback(async (member: Member) => {
    setDeleteMember(member);
    setIsCheckingDelete(true);
    try {
      const result = await membersApi.canDelete(member.id);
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
    setDeleteMember(null);
    setCanDelete(true);
    setDeleteMessage('');
  }, []);

  const confirmDelete = useCallback(async () => {
    if (!deleteMember || !canDelete) return;
    setIsDeleting(true);
    try {
      await membersApi.delete(deleteMember.id);
      toast.success('Member deleted successfully');
      closeDeleteModal();
      fetchMembers();
    } catch (e: unknown) {
      toast.error(e instanceof Error ? e.message : 'Error deleting member');
    } finally {
      setIsDeleting(false);
    }
  }, [deleteMember, canDelete, closeDeleteModal, fetchMembers]);

  return {
    members,
    pagination,
    isLoading,
    isOperating,
    search,
    setSearch,
    offset,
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
  };
}
