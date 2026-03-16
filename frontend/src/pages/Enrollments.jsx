import { useState, useEffect } from 'react';
import api from '../api/axios';
import toast from 'react-hot-toast';
import Table from '../components/Table';
import Modal from '../components/Modal';

export default function Enrollments() {
  const [enrollments, setEnrollments] = useState([]);
  const [students, setStudents] = useState([]);
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingEnrollment, setEditingEnrollment] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  const [formData, setFormData] = useState({
    student: '',
    course: '',
    grade: '',
    status: 'active',
  });

  useEffect(() => {
    fetchEnrollments();
    fetchStudents();
    fetchCourses();
  }, [currentPage, searchTerm]);

  const fetchEnrollments = async () => {
    try {
      const params = new URLSearchParams({
        page: currentPage,
        search: searchTerm,
      });
      const response = await api.get(`/enrollments/?${params}`);
      setEnrollments(response.data.results);
      setTotalPages(Math.ceil(response.data.count / 20));
    } catch (error) {
      toast.error('Failed to load enrollments');
    } finally {
      setLoading(false);
    }
  };

  const fetchStudents = async () => {
    try {
      const response = await api.get('/students/?page_size=1000');
      setStudents(response.data.results);
    } catch (error) {
      console.error('Failed to load students');
    }
  };

  const fetchCourses = async () => {
    try {
      const response = await api.get('/courses/?page_size=1000');
      setCourses(response.data.results);
    } catch (error) {
      console.error('Failed to load courses');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingEnrollment) {
        await api.put(`/enrollments/${editingEnrollment.id}/`, formData);
        toast.success('Enrollment updated successfully');
      } else {
        await api.post('/enrollments/', formData);
        toast.success('Student enrolled successfully');
      }
      setShowModal(false);
      setEditingEnrollment(null);
      resetForm();
      fetchEnrollments();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to save enrollment');
    }
  };

  const handleEdit = (enrollment) => {
    setEditingEnrollment(enrollment);
    setFormData({
      student: enrollment.student,
      course: enrollment.course,
      grade: enrollment.grade,
      status: enrollment.status,
    });
    setShowModal(true);
  };

  const handleDelete = async (enrollment) => {
    if (window.confirm('Are you sure you want to remove this enrollment?')) {
      try {
        await api.delete(`/enrollments/${enrollment.id}/`);
        toast.success('Enrollment removed successfully');
        fetchEnrollments();
      } catch (error) {
        toast.error('Failed to remove enrollment');
      }
    }
  };

  const resetForm = () => {
    setFormData({
      student: '',
      course: '',
      grade: '',
      status: 'active',
    });
  };

  const openAddModal = () => {
    setEditingEnrollment(null);
    resetForm();
    setShowModal(true);
  };

  const columns = [
    { key: 'student_name', label: 'Student' },
    { key: 'course_title', label: 'Course' },
    { key: 'course_code', label: 'Course Code' },
    { key: 'status', label: 'Status', format: (status) => status.charAt(0).toUpperCase() + status.slice(1) },
    { key: 'grade', label: 'Grade' },
    { key: 'date_enrolled', label: 'Enrolled', format: (date) => new Date(date).toLocaleDateString() },
  ];

  const actions = [
    {
      label: 'Edit',
      onClick: handleEdit,
      className: 'text-blue-600 hover:text-blue-900',
    },
    {
      label: 'Remove',
      onClick: handleDelete,
      className: 'text-red-600 hover:text-red-900',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Enrollments</h1>
        <button
          onClick={openAddModal}
          className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700"
        >
          Enroll Student
        </button>
      </div>

      <div className="flex items-center space-x-4">
        <div className="flex-1">
          <input
            type="text"
            placeholder="Search enrollments..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>

      <Table
        data={enrollments}
        columns={columns}
        actions={actions}
        loading={loading}
        currentPage={currentPage}
        totalPages={totalPages}
        onPageChange={setCurrentPage}
      />

      <Modal
        isOpen={showModal}
        onClose={() => setShowModal(false)}
        title={editingEnrollment ? 'Edit Enrollment' : 'Enroll Student'}
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Student</label>
            <select
              required
              value={formData.student}
              onChange={(e) => setFormData({ ...formData, student: e.target.value })}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Select a student</option>
              {students.map((student) => (
                <option key={student.id} value={student.id}>
                  {student.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Course</label>
            <select
              required
              value={formData.course}
              onChange={(e) => setFormData({ ...formData, course: e.target.value })}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Select a course</option>
              {courses.map((course) => (
                <option key={course.id} value={course.id}>
                  {course.code} - {course.title}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Status</label>
            <select
              value={formData.status}
              onChange={(e) => setFormData({ ...formData, status: e.target.value })}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="active">Active</option>
              <option value="dropped">Dropped</option>
              <option value="completed">Completed</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Grade</label>
            <select
              value={formData.grade}
              onChange={(e) => setFormData({ ...formData, grade: e.target.value })}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Not Graded</option>
              <option value="A">A</option>
              <option value="B">B</option>
              <option value="C">C</option>
              <option value="D">D</option>
              <option value="F">F</option>
            </select>
          </div>
          <div className="flex justify-end space-x-3">
            <button
              type="button"
              onClick={() => setShowModal(false)}
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 border border-gray-300 rounded-md hover:bg-gray-200"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700"
            >
              {editingEnrollment ? 'Update' : 'Enroll'} Student
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}