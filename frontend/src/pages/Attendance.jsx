import { useState, useEffect } from 'react';
import api from '../api/axios';
import toast from 'react-hot-toast';
import Table from '../components/Table';

export default function Attendance() {
  const [courses, setCourses] = useState([]);
  const [selectedCourse, setSelectedCourse] = useState('');
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
  const [enrollments, setEnrollments] = useState([]);
  const [attendanceData, setAttendanceData] = useState({});
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [viewMode, setViewMode] = useState('mark'); // 'mark' or 'view'
  const [attendanceRecords, setAttendanceRecords] = useState([]);

  useEffect(() => {
    fetchCourses();
  }, []);

  useEffect(() => {
    if (selectedCourse && selectedDate) {
      if (viewMode === 'mark') {
        fetchEnrollmentsAndAttendance();
      } else {
        fetchAttendanceRecords();
      }
    }
  }, [selectedCourse, selectedDate, viewMode]);

  const fetchCourses = async () => {
    try {
      const response = await api.get('/courses/?page_size=1000');
      setCourses(response.data.results);
    } catch (error) {
      toast.error('Failed to load courses');
    }
  };

  const fetchEnrollmentsAndAttendance = async () => {
    setLoading(true);
    try {
      // Fetch enrollments for the course
      const enrollmentsResponse = await api.get(`/enrollments/?course=${selectedCourse}&status=active&page_size=1000`);
      const enrollments = enrollmentsResponse.data.results;
      setEnrollments(enrollments);

      // Fetch existing attendance for the date
      const attendanceResponse = await api.get(`/attendance/?course=${selectedCourse}&date=${selectedDate}&page_size=1000`);
      const attendanceRecords = attendanceResponse.data.results;

      // Create attendance data map
      const attendanceMap = {};
      attendanceRecords.forEach(record => {
        attendanceMap[record.student] = record.status;
      });

      // Initialize attendance data for all enrolled students
      const initialAttendance = {};
      enrollments.forEach(enrollment => {
        initialAttendance[enrollment.student] = attendanceMap[enrollment.student] || 'present';
      });

      setAttendanceData(initialAttendance);
    } catch (error) {
      toast.error('Failed to load attendance data');
    } finally {
      setLoading(false);
    }
  };

  const fetchAttendanceRecords = async () => {
    setLoading(true);
    try {
      const response = await api.get(`/attendance/?course=${selectedCourse}&date=${selectedDate}&page_size=1000`);
      setAttendanceRecords(response.data.results);
    } catch (error) {
      toast.error('Failed to load attendance records');
    } finally {
      setLoading(false);
    }
  };

  const handleAttendanceChange = (studentId, status) => {
    setAttendanceData(prev => ({
      ...prev,
      [studentId]: status,
    }));
  };

  const handleSaveAttendance = async () => {
    setSaving(true);
    try {
      const attendanceRecords = Object.entries(attendanceData).map(([studentId, status]) => ({
        student: studentId,
        status: status,
      }));

      await api.post('/attendance/bulk-mark/', {
        course: selectedCourse,
        date: selectedDate,
        attendance_data: attendanceRecords,
      });

      toast.success('Attendance saved successfully');
    } catch (error) {
      toast.error('Failed to save attendance');
    } finally {
      setSaving(false);
    }
  };

  const markColumns = [
    { key: 'student_name', label: 'Student Name' },
    {
      key: 'attendance',
      label: 'Attendance',
      render: (row) => (
        <select
          value={attendanceData[row.student] || 'present'}
          onChange={(e) => handleAttendanceChange(row.student, e.target.value)}
          className="px-2 py-1 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="present">Present</option>
          <option value="absent">Absent</option>
          <option value="late">Late</option>
        </select>
      ),
    },
  ];

  const viewColumns = [
    { key: 'student_name', label: 'Student Name' },
    { key: 'status', label: 'Status', render: (row) => (
      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
        row.status === 'present' ? 'bg-green-100 text-green-800' :
        row.status === 'absent' ? 'bg-red-100 text-red-800' :
        'bg-yellow-100 text-yellow-800'
      }`}>
        {row.status.charAt(0).toUpperCase() + row.status.slice(1)}
      </span>
    )},
    { key: 'date', label: 'Date' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Attendance</h1>
      </div>

      {/* Mode Tabs */}
      <div className="bg-white p-4 rounded-lg shadow">
        <div className="flex space-x-4">
          <button
            onClick={() => setViewMode('mark')}
            className={`px-4 py-2 rounded-md font-medium ${
              viewMode === 'mark'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            Mark Attendance
          </button>
          <button
            onClick={() => setViewMode('view')}
            className={`px-4 py-2 rounded-md font-medium ${
              viewMode === 'view'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            View Attendance
          </button>
        </div>
      </div>

      {/* Course and Date Selection */}
      <div className="bg-white p-6 rounded-lg shadow">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Select Course</label>
            <select
              value={selectedCourse}
              onChange={(e) => setSelectedCourse(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Choose a course</option>
              {courses.map((course) => (
                <option key={course.id} value={course.id}>
                  {course.code} - {course.title}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Select Date</label>
            <input
              type="date"
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          {viewMode === 'mark' && (
            <div className="flex items-end">
              <button
                onClick={handleSaveAttendance}
                disabled={saving || !selectedCourse || !selectedDate}
                className="w-full bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {saving ? 'Saving...' : 'Save Attendance'}
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Attendance Table */}
      {selectedCourse && selectedDate && (
        <div className="bg-white shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-lg leading-6 font-medium text-gray-900 mb-4">
              {viewMode === 'mark' ? 'Mark' : 'View'} Attendance for {courses.find(c => c.id == selectedCourse)?.title} on {new Date(selectedDate).toLocaleDateString()}
            </h3>
            {loading ? (
              <div className="flex items-center justify-center h-32">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              </div>
            ) : viewMode === 'mark' ? (
              enrollments.length > 0 ? (
                <Table
                  data={enrollments}
                  columns={markColumns}
                  loading={false}
                  showPagination={false}
                />
              ) : (
                <p className="text-center py-8 text-gray-500">No students enrolled in this course.</p>
              )
            ) : (
              attendanceRecords.length > 0 ? (
                <Table
                  data={attendanceRecords}
                  columns={viewColumns}
                  loading={false}
                  showPagination={true}
                />
              ) : (
                <p className="text-center py-8 text-gray-500">No attendance records found for this date.</p>
              )
            )}
          </div>
        </div>
      )}

      {!selectedCourse && (
        <div className="bg-white shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <div className="text-center py-12">
              <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
              <h3 className="mt-2 text-sm font-medium text-gray-900">Select a course and date</h3>
              <p className="mt-1 text-sm text-gray-500">Choose a course and date to mark attendance.</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}