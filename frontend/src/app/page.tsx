'use client';

import { useState, useEffect } from 'react';
import { booksApi, membersApi, borrowingApi, configApi, Book, Member, Borrowing, AppConfig } from '@/lib/api';

type Tab = 'dashboard' | 'books' | 'members' | 'borrowing';

// Format date to local format (handles timezone correctly)
const formatDate = (dateStr: string) => {
  if (!dateStr) return '-';
  const date = new Date(dateStr);
  // Use UTC methods to avoid timezone shift
  return new Intl.DateTimeFormat('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    timeZone: 'UTC'
  }).format(date);
};

export default function Home() {
  const [tab, setTab] = useState<Tab>('dashboard');
  const [books, setBooks] = useState<Book[]>([]);
  const [members, setMembers] = useState<Member[]>([]);
  const [borrowed, setBorrowed] = useState<Borrowing[]>([]);
  const [overdue, setOverdue] = useState<Borrowing[]>([]);
  const [appConfig, setAppConfig] = useState<AppConfig | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [booksData, membersData, borrowedData, overdueData, configData] = await Promise.all([
        booksApi.getAll(),
        membersApi.getAll(),
        borrowingApi.getBorrowed(),
        borrowingApi.getOverdue(),
        configApi.get(),
      ]);
      setBooks(booksData);
      setMembers(membersData);
      setBorrowed(borrowedData);
      setOverdue(overdueData);
      setAppConfig(configData);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Failed to load data');
    }
  };

  return (
    <>
      <header>
        <div className="container">
          <h1>📚 Neighborhood Library</h1>
          <nav>
            <a href="#" className={tab === 'dashboard' ? 'active' : ''} onClick={() => setTab('dashboard')}>Dashboard</a>
            <a href="#" className={tab === 'books' ? 'active' : ''} onClick={() => setTab('books')}>Books</a>
            <a href="#" className={tab === 'members' ? 'active' : ''} onClick={() => setTab('members')}>Members</a>
            <a href="#" className={tab === 'borrowing' ? 'active' : ''} onClick={() => setTab('borrowing')}>Borrowing</a>
          </nav>
        </div>
      </header>
      <main className="container">
        {error && <div className="error">{error}</div>}
        {tab === 'dashboard' && <Dashboard books={books} members={members} borrowed={borrowed} overdue={overdue} />}
        {tab === 'books' && <BooksTab books={books} appConfig={appConfig} onRefresh={loadData} />}
        {tab === 'members' && <MembersTab members={members} onRefresh={loadData} />}
        {tab === 'borrowing' && <BorrowingTab books={books} members={members} borrowed={borrowed} onRefresh={loadData} />}
      </main>
    </>
  );
}

function Dashboard({ books, members, borrowed, overdue }: { books: Book[]; members: Member[]; borrowed: Borrowing[]; overdue: Borrowing[] }) {
  const totalBooks = books.reduce((sum, b) => sum + b.total_copies, 0);
  const availableBooks = books.reduce((sum, b) => sum + b.available_copies, 0);

  return (
    <>
      <div className="stats">
        <div className="stat-card"><h3>{books.length}</h3><p>Book Titles</p></div>
        <div className="stat-card"><h3>{totalBooks}</h3><p>Total Copies</p></div>
        <div className="stat-card"><h3>{availableBooks}</h3><p>Available</p></div>
        <div className="stat-card"><h3>{members.length}</h3><p>Members</p></div>
        <div className="stat-card"><h3>{borrowed.length}</h3><p>Currently Borrowed</p></div>
        <div className="stat-card" style={{ background: overdue.length > 0 ? '#fee2e2' : undefined }}>
          <h3>{overdue.length}</h3><p>Overdue</p>
        </div>
      </div>
      {overdue.length > 0 && (
        <div className="card">
          <h2>⚠️ Overdue Books</h2>
          <table className="table">
            <thead><tr><th>Book</th><th>Member</th><th>Due Date</th><th>Days Overdue</th><th>Fine</th></tr></thead>
            <tbody>
              {overdue.map(b => (
                <tr key={b.id}>
                  <td>{b.title}</td>
                  <td>{b.member_name}</td>
                  <td>{formatDate(b.due_date)}</td>
                  <td><span className="badge badge-danger">{(b as { days_overdue?: number }).days_overdue} days</span></td>
                  <td><span className="badge badge-danger">${Number((b as { calculated_fine?: string | number }).calculated_fine || 0).toFixed(2)}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}


function BooksTab({ books, appConfig, onRefresh }: { books: Book[]; appConfig: AppConfig | null; onRefresh: () => void }) {
  const [search, setSearch] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [deleteBookId, setDeleteBookId] = useState<number | null>(null);
  const [deleteBookTitle, setDeleteBookTitle] = useState('');
  const [canDeleteBook, setCanDeleteBook] = useState(true);
  const [deleteMessage, setDeleteMessage] = useState('');
  const [editBook, setEditBook] = useState<Book | null>(null);
  const [form, setForm] = useState({ title: '', author: '', isbn: '', publisher: '', publication_year: '', genre: '', total_copies: '1' });
  const [errors, setErrors] = useState<{ [key: string]: string }>({});
  const [error, setError] = useState('');

  const defaultCopies = appConfig?.DEFAULT_TOTAL_COPIES || 1;
  const maxCopies = appConfig?.MAX_TOTAL_COPIES || 100;

  const filtered = books.filter(b => 
    b.title.toLowerCase().includes(search.toLowerCase()) || 
    b.author.toLowerCase().includes(search.toLowerCase())
  );

  const openModal = (book?: Book) => {
    if (book) {
      setEditBook(book);
      setForm({
        title: book.title,
        author: book.author,
        isbn: book.isbn || '',
        publisher: book.publisher || '',
        publication_year: book.publication_year?.toString() || '',
        genre: book.genre || '',
        total_copies: book.total_copies.toString(),
      });
    } else {
      setEditBook(null);
      setForm({ title: '', author: '', isbn: '', publisher: '', publication_year: '', genre: '', total_copies: defaultCopies.toString() });
    }
    setShowModal(true);
    setError('');
    setErrors({});
  };

  const validateForm = () => {
    const newErrors: { [key: string]: string } = {};
    
    if (!form.title.trim()) {
      newErrors.title = 'Title is required';
    } else if (form.title.trim().length < 2) {
      newErrors.title = 'Title must be at least 2 characters';
    }
    
    if (!form.author.trim()) {
      newErrors.author = 'Author is required';
    } else if (form.author.trim().length < 2) {
      newErrors.author = 'Author must be at least 2 characters';
    }
    
    if (form.isbn && !/^[\d-]{10,17}$/.test(form.isbn.replace(/\s/g, ''))) {
      newErrors.isbn = 'Invalid ISBN format';
    }
    
    if (form.publication_year) {
      const year = parseInt(form.publication_year);
      if (isNaN(year) || year < 1000 || year > new Date().getFullYear()) {
        newErrors.publication_year = 'Invalid year';
      }
    }
    
    const copies = parseInt(form.total_copies);
    if (isNaN(copies) || copies < 1) {
      newErrors.total_copies = 'Must be at least 1';
    } else if (copies > maxCopies) {
      newErrors.total_copies = `Cannot exceed ${maxCopies}`;
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async () => {
    if (!validateForm()) return;
    
    try {
      const data = {
        title: form.title.trim(),
        author: form.author.trim(),
        isbn: form.isbn.trim() || undefined,
        publisher: form.publisher.trim() || undefined,
        publication_year: form.publication_year ? parseInt(form.publication_year) : undefined,
        genre: form.genre.trim() || undefined,
        total_copies: parseInt(form.total_copies),
      };
      if (editBook) {
        await booksApi.update(editBook.id, data);
      } else {
        await booksApi.create(data);
      }
      setShowModal(false);
      onRefresh();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Error saving book');
    }
  };

  const openDeleteModal = async (book: Book) => {
    setDeleteBookId(book.id);
    setDeleteBookTitle(book.title);
    setError('');
    try {
      const result = await booksApi.canDelete(book.id);
      setCanDeleteBook(result.can_delete);
      setDeleteMessage(result.message || '');
    } catch {
      setCanDeleteBook(false);
      setDeleteMessage('Error checking delete status');
    }
    setShowDeleteModal(true);
  };

  const confirmDelete = async () => {
    if (deleteBookId && canDeleteBook) {
      try {
        await booksApi.delete(deleteBookId);
        setShowDeleteModal(false);
        setDeleteBookId(null);
        setDeleteBookTitle('');
        onRefresh();
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : 'Error deleting book');
      }
    }
  };

  const closeDeleteModal = () => {
    setShowDeleteModal(false);
    setDeleteBookId(null);
    setDeleteBookTitle('');
    setCanDeleteBook(true);
    setDeleteMessage('');
  };

  return (
    <>
      <div className="card">
        <div className="search-box">
          <input placeholder="Search books..." value={search} onChange={e => setSearch(e.target.value)} />
          <button className="btn btn-primary" onClick={() => openModal()}>+ Add Book</button>
        </div>
        <table className="table">
          <thead><tr><th>Title</th><th>Author</th><th>Genre</th><th>Available</th><th>Actions</th></tr></thead>
          <tbody>
            {filtered.map(book => (
              <tr key={book.id}>
                <td>{book.title}</td>
                <td>{book.author}</td>
                <td>{book.genre || '-'}</td>
                <td>
                  <span className={`badge ${book.available_copies > 0 ? 'badge-success' : 'badge-danger'}`}>
                    {book.available_copies}/{book.total_copies}
                  </span>
                </td>
                <td className="actions">
                  <button className="btn btn-primary" onClick={() => openModal(book)}>Edit</button>
                  <button className="btn btn-danger" onClick={() => openDeleteModal(book)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>{editBook ? 'Edit Book' : 'Add Book'}</h2>
            {error && <div className="error">{error}</div>}
            <div className="form-group">
              <label>Title *</label>
              <input 
                value={form.title} 
                onChange={e => setForm({ ...form, title: e.target.value })} 
                className={errors.title ? 'input-error' : ''}
              />
              {errors.title && <span className="field-error">{errors.title}</span>}
            </div>
            <div className="form-group">
              <label>Author *</label>
              <input 
                value={form.author} 
                onChange={e => setForm({ ...form, author: e.target.value })}
                className={errors.author ? 'input-error' : ''}
              />
              {errors.author && <span className="field-error">{errors.author}</span>}
            </div>
            <div className="form-group">
              <label>ISBN</label>
              <input 
                value={form.isbn} 
                onChange={e => setForm({ ...form, isbn: e.target.value })}
                placeholder="e.g., 978-0-123456-78-9"
                className={errors.isbn ? 'input-error' : ''}
              />
              {errors.isbn && <span className="field-error">{errors.isbn}</span>}
            </div>
            <div className="form-group">
              <label>Genre</label>
              <input value={form.genre} onChange={e => setForm({ ...form, genre: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Publication Year</label>
              <input 
                type="number" 
                value={form.publication_year} 
                onChange={e => setForm({ ...form, publication_year: e.target.value })}
                placeholder="e.g., 2020"
                className={errors.publication_year ? 'input-error' : ''}
              />
              {errors.publication_year && <span className="field-error">{errors.publication_year}</span>}
            </div>
            <div className="form-group">
              <label>Total Copies * (max: {maxCopies})</label>
              <input 
                type="number" 
                min="1"
                max={maxCopies}
                value={form.total_copies} 
                onChange={e => setForm({ ...form, total_copies: e.target.value })}
                className={errors.total_copies ? 'input-error' : ''}
              />
              {errors.total_copies && <span className="field-error">{errors.total_copies}</span>}
            </div>
            <div className="modal-actions">
              <button className="btn" onClick={() => setShowModal(false)}>Cancel</button>
              <button className="btn btn-primary" onClick={handleSubmit}>Save</button>
            </div>
          </div>
        </div>
      )}

      {showDeleteModal && (
        <div className="modal-overlay" onClick={closeDeleteModal}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            {canDeleteBook ? (
              <>
                <h2>Confirm Delete</h2>
                <p>Are you sure you want to delete &quot;{deleteBookTitle}&quot;?</p>
                <p style={{ color: '#666', fontSize: '14px' }}>This action cannot be undone.</p>
                {error && <div className="error">{error}</div>}
                <div className="modal-actions">
                  <button className="btn" onClick={closeDeleteModal}>Cancel</button>
                  <button className="btn btn-danger" onClick={confirmDelete}>Delete</button>
                </div>
              </>
            ) : (
              <>
                <h2>Cannot Delete</h2>
                <p>&quot;{deleteBookTitle}&quot; cannot be deleted.</p>
                <p style={{ color: '#dc2626', fontSize: '14px' }}>{deleteMessage}</p>
                <div className="modal-actions">
                  <button className="btn btn-primary" onClick={closeDeleteModal}>OK</button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}


function MembersTab({ members, onRefresh }: { members: Member[]; onRefresh: () => void }) {
  const [search, setSearch] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [deleteMemberId, setDeleteMemberId] = useState<number | null>(null);
  const [deleteMemberName, setDeleteMemberName] = useState('');
  const [canDeleteMember, setCanDeleteMember] = useState(true);
  const [deleteMessage, setDeleteMessage] = useState('');
  const [editMember, setEditMember] = useState<Member | null>(null);
  const [form, setForm] = useState({ name: '', email: '', phone: '', address: '' });
  const [errors, setErrors] = useState<{ [key: string]: string }>({});
  const [error, setError] = useState('');

  const filtered = members.filter(m => 
    m.name.toLowerCase().includes(search.toLowerCase()) || 
    m.email.toLowerCase().includes(search.toLowerCase())
  );

  const openModal = (member?: Member) => {
    if (member) {
      setEditMember(member);
      setForm({ name: member.name, email: member.email, phone: member.phone || '', address: member.address || '' });
    } else {
      setEditMember(null);
      setForm({ name: '', email: '', phone: '', address: '' });
    }
    setShowModal(true);
    setError('');
    setErrors({});
  };

  const validateForm = () => {
    const newErrors: { [key: string]: string } = {};
    
    if (!form.name.trim()) {
      newErrors.name = 'Name is required';
    } else if (form.name.trim().length < 2) {
      newErrors.name = 'Name must be at least 2 characters';
    }
    
    if (!form.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) {
      newErrors.email = 'Invalid email format';
    }
    
    if (form.phone && !/^[\d\s\-+()]{7,20}$/.test(form.phone)) {
      newErrors.phone = 'Invalid phone format';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async () => {
    if (!validateForm()) return;
    
    try {
      const data = {
        name: form.name.trim(),
        email: form.email.trim().toLowerCase(),
        phone: form.phone.trim() || undefined,
        address: form.address.trim() || undefined,
      };
      if (editMember) {
        await membersApi.update(editMember.id, data);
      } else {
        await membersApi.create(data);
      }
      setShowModal(false);
      onRefresh();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Error saving member');
    }
  };

  const openDeleteModal = async (member: Member) => {
    setDeleteMemberId(member.id);
    setDeleteMemberName(member.name);
    setError('');
    try {
      const result = await membersApi.canDelete(member.id);
      setCanDeleteMember(result.can_delete);
      setDeleteMessage(result.message || '');
    } catch {
      setCanDeleteMember(false);
      setDeleteMessage('Error checking delete status');
    }
    setShowDeleteModal(true);
  };

  const confirmDelete = async () => {
    if (deleteMemberId && canDeleteMember) {
      try {
        await membersApi.delete(deleteMemberId);
        setShowDeleteModal(false);
        setDeleteMemberId(null);
        setDeleteMemberName('');
        onRefresh();
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : 'Error deleting member');
      }
    }
  };

  const closeDeleteModal = () => {
    setShowDeleteModal(false);
    setDeleteMemberId(null);
    setDeleteMemberName('');
    setCanDeleteMember(true);
    setDeleteMessage('');
  };

  return (
    <>
      <div className="card">
        <div className="search-box">
          <input placeholder="Search members..." value={search} onChange={e => setSearch(e.target.value)} />
          <button className="btn btn-primary" onClick={() => openModal()}>+ Add Member</button>
        </div>
        <table className="table">
          <thead><tr><th>Name</th><th>Email</th><th>Phone</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody>
            {filtered.map(member => (
              <tr key={member.id}>
                <td>{member.name}</td>
                <td>{member.email}</td>
                <td>{member.phone || '-'}</td>
                <td><span className={`badge ${member.is_active ? 'badge-success' : 'badge-danger'}`}>{member.is_active ? 'Active' : 'Inactive'}</span></td>
                <td className="actions">
                  <button className="btn btn-primary" onClick={() => openModal(member)}>Edit</button>
                  <button className="btn btn-danger" onClick={() => openDeleteModal(member)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>{editMember ? 'Edit Member' : 'Add Member'}</h2>
            {error && <div className="error">{error}</div>}
            <div className="form-group">
              <label>Name *</label>
              <input 
                value={form.name} 
                onChange={e => setForm({ ...form, name: e.target.value })}
                className={errors.name ? 'input-error' : ''}
              />
              {errors.name && <span className="field-error">{errors.name}</span>}
            </div>
            <div className="form-group">
              <label>Email *</label>
              <input 
                type="email" 
                value={form.email} 
                onChange={e => setForm({ ...form, email: e.target.value })}
                placeholder="example@email.com"
                className={errors.email ? 'input-error' : ''}
              />
              {errors.email && <span className="field-error">{errors.email}</span>}
            </div>
            <div className="form-group">
              <label>Phone</label>
              <input 
                value={form.phone} 
                onChange={e => setForm({ ...form, phone: e.target.value })}
                placeholder="e.g., 555-123-4567"
                className={errors.phone ? 'input-error' : ''}
              />
              {errors.phone && <span className="field-error">{errors.phone}</span>}
            </div>
            <div className="form-group">
              <label>Address</label>
              <input value={form.address} onChange={e => setForm({ ...form, address: e.target.value })} />
            </div>
            <div className="modal-actions">
              <button className="btn" onClick={() => setShowModal(false)}>Cancel</button>
              <button className="btn btn-primary" onClick={handleSubmit}>Save</button>
            </div>
          </div>
        </div>
      )}

      {showDeleteModal && (
        <div className="modal-overlay" onClick={closeDeleteModal}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            {canDeleteMember ? (
              <>
                <h2>Confirm Delete</h2>
                <p>Are you sure you want to delete &quot;{deleteMemberName}&quot;?</p>
                <p style={{ color: '#666', fontSize: '14px' }}>This action cannot be undone.</p>
                {error && <div className="error">{error}</div>}
                <div className="modal-actions">
                  <button className="btn" onClick={closeDeleteModal}>Cancel</button>
                  <button className="btn btn-danger" onClick={confirmDelete}>Delete</button>
                </div>
              </>
            ) : (
              <>
                <h2>Cannot Delete</h2>
                <p>&quot;{deleteMemberName}&quot; cannot be deleted.</p>
                <p style={{ color: '#dc2626', fontSize: '14px' }}>{deleteMessage}</p>
                <div className="modal-actions">
                  <button className="btn btn-primary" onClick={closeDeleteModal}>OK</button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}


function BorrowingTab({ books, members, borrowed, onRefresh }: { books: Book[]; members: Member[]; borrowed: Borrowing[]; onRefresh: () => void }) {
  const [showBorrowModal, setShowBorrowModal] = useState(false);
  const [borrowForm, setBorrowForm] = useState({ book_id: '', member_id: '' });
  const [error, setError] = useState('');

  const availableBooks = books.filter(b => b.available_copies > 0);
  const activeMembers = members.filter(m => m.is_active);

  const handleBorrow = async () => {
    try {
      const result = await borrowingApi.borrow({
        book_id: parseInt(borrowForm.book_id),
        member_id: parseInt(borrowForm.member_id),
      });
      if (result.success) {
        setShowBorrowModal(false);
        setBorrowForm({ book_id: '', member_id: '' });
        onRefresh();
      } else {
        setError(result.message || 'Unable to borrow book');
      }
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Error borrowing book');
    }
  };

  const handleReturn = async (bookId: number, memberId: number) => {
    try {
      await borrowingApi.return({ book_id: bookId, member_id: memberId });
      onRefresh();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Error returning book');
    }
  };

  return (
    <>
      <div className="card">
        <div className="search-box">
          <h2 style={{ flex: 1 }}>Currently Borrowed Books</h2>
          <button className="btn btn-primary" onClick={() => { setShowBorrowModal(true); setError(''); }}>+ Borrow Book</button>
        </div>
        {error && <div className="error">{error}</div>}
        <table className="table">
          <thead><tr><th>Book</th><th>Author</th><th>Member</th><th>Borrow Date</th><th>Due Date</th><th>Status</th><th>Fine</th><th>Actions</th></tr></thead>
          <tbody>
            {borrowed.length === 0 ? (
              <tr><td colSpan={8} style={{ textAlign: 'center', padding: '40px' }}>No books currently borrowed</td></tr>
            ) : (
              borrowed.map(b => (
                <tr key={b.id}>
                  <td>{b.title}</td>
                  <td>{b.author}</td>
                  <td>{b.member_name}</td>
                  <td>{formatDate(b.borrow_date)}</td>
                  <td>{formatDate(b.due_date)}</td>
                  <td>
                    <span className={`badge ${b.is_overdue ? 'badge-danger' : 'badge-warning'}`}>
                      {b.is_overdue ? 'Overdue' : 'Borrowed'}
                    </span>
                  </td>
                  <td>
                    {b.is_overdue ? (
                      <span className="badge badge-danger">${Number(b.fine_amount || 0).toFixed(2)}</span>
                    ) : (
                      <span className="badge badge-success">$0.00</span>
                    )}
                  </td>
                  <td>
                    <button className="btn btn-success" onClick={() => handleReturn(b.book_id, b.member_id)}>Return</button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {showBorrowModal && (
        <div className="modal-overlay" onClick={() => setShowBorrowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>Borrow a Book</h2>
            {error && <div className="error">{error}</div>}
            <div className="form-group">
              <label>Select Book *</label>
              <select value={borrowForm.book_id} onChange={e => setBorrowForm({ ...borrowForm, book_id: e.target.value })}>
                <option value="">-- Select a book --</option>
                {availableBooks.map(book => (
                  <option key={book.id} value={book.id}>{book.title} by {book.author} ({book.available_copies} available)</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>Select Member *</label>
              <select value={borrowForm.member_id} onChange={e => setBorrowForm({ ...borrowForm, member_id: e.target.value })}>
                <option value="">-- Select a member --</option>
                {activeMembers.map(member => (
                  <option key={member.id} value={member.id}>{member.name} ({member.email})</option>
                ))}
              </select>
            </div>
            <div className="modal-actions">
              <button className="btn" onClick={() => setShowBorrowModal(false)}>Cancel</button>
              <button className="btn btn-primary" onClick={handleBorrow} disabled={!borrowForm.book_id || !borrowForm.member_id}>Borrow</button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
