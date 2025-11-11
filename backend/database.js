
const fs = require('fs');
const path = require('path');

const DB_DIR = path.join(__dirname, 'database');
const USERS_FILE = path.join(DB_DIR, 'users.json');
const FEEDBACKS_FILE = path.join(DB_DIR, 'feedbacks.json');
const REPLIES_FILE = path.join(DB_DIR, 'replies.json');

if (!fs.existsSync(DB_DIR)) {
    fs.mkdirSync(DB_DIR, { recursive: true });
}

function initDatabase() {
    if (!fs.existsSync(USERS_FILE)) {
        fs.writeFileSync(USERS_FILE, JSON.stringify({ students: [], teachers: [] }, null, 2));
    }
    if (!fs.existsSync(FEEDBACKS_FILE)) {
        fs.writeFileSync(FEEDBACKS_FILE, JSON.stringify([], null, 2));
    }
    if (!fs.existsSync(REPLIES_FILE)) {
        fs.writeFileSync(REPLIES_FILE, JSON.stringify([], null, 2));
    }
}
function loadUsers() {
    initDatabase();
    try {
        const data = fs.readFileSync(USERS_FILE, 'utf8');
        return JSON.parse(data);
    } catch (error) {
        return { students: [], teachers: [] };
    }
}

function loadFeedbacks() {
    initDatabase();
    try {
        const data = fs.readFileSync(FEEDBACKS_FILE, 'utf8');
        return JSON.parse(data);
    } catch (error) {
        return [];
    }
}

function loadReplies() {
    initDatabase();
    try {
        const data = fs.readFileSync(REPLIES_FILE, 'utf8');
        return JSON.parse(data);
    } catch (error) {
        return [];
    }
}

function saveUsers(users) {
    fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2));
}

function saveFeedbacks(feedbacks) {
    fs.writeFileSync(FEEDBACKS_FILE, JSON.stringify(feedbacks, null, 2));
}

function saveReplies(replies) {
    fs.writeFileSync(REPLIES_FILE, JSON.stringify(replies, null, 2));
}

function addUser(userId, role, name, email, password) {
    const users = loadUsers();
    const user = {
        id: userId,
        name: name,
        email: email,
        password: password,
        role: role,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
    };

    const allUsers = [...users.students, ...users.teachers];
    if (allUsers.find(u => u.email === email && u.role === role)) {
        throw new Error(`User with email ${email} and role ${role} already exists`);
    }

    if (role === 'student') {
        users.students.push(user);
    } else if (role === 'faculty' || role === 'teacher') {
        users.teachers.push(user);
    } else {
        throw new Error(`Invalid role: ${role}. Must be 'student' or 'faculty'`);
    }

    saveUsers(users);
    return user;
}

function getUserByEmail(email, role) {
    const users = loadUsers();
    const userArray = role === 'student' ? users.students : users.teachers;
    return userArray.find(u => u.email === email) || null;
}

function getAllUsers(role = 'all') {
    const users = loadUsers();
    if (role === 'student') {
        return users.students;
    } else if (role === 'faculty' || role === 'teacher') {
        return users.teachers;
    } else {
        return [...users.students, ...users.teachers];
    }
}

function updateUser(email, role, updates) {
    const users = loadUsers();
    const userArray = role === 'student' ? users.students : users.teachers;
    const userIndex = userArray.findIndex(u => u.email === email);
    
    if (userIndex === -1) {
        throw new Error(`User with email ${email} and role ${role} not found`);
    }

    const user = userArray[userIndex];
    
    if (updates.name) user.name = updates.name;
    if (updates.newEmail) {
        // Check if new email already exists
        const allUsers = [...users.students, ...users.teachers];
        if (allUsers.find(u => u.email === updates.newEmail)) {
            throw new Error(`Email ${updates.newEmail} already exists`);
        }
        user.email = updates.newEmail;
    }
    if (updates.password) user.password = updates.password;
    user.updated_at = new Date().toISOString();

    userArray[userIndex] = user;
    saveUsers(users);
    return user;
}

function deleteUser(email, role) {
    const users = loadUsers();
    const userArray = role === 'student' ? users.students : users.teachers;
    const userIndex = userArray.findIndex(u => u.email === email);
    
    if (userIndex === -1) {
        throw new Error(`User with email ${email} and role ${role} not found`);
    }

    const deletedUser = userArray[userIndex];
    userArray.splice(userIndex, 1);
    saveUsers(users);

    const feedbacks = loadFeedbacks();
    const filteredFeedbacks = feedbacks.filter(f => {
        if (role === 'student') {
            return f.student_email !== email;
        } else {
            return f.faculty_email !== email;
        }
    });
    saveFeedbacks(filteredFeedbacks);

    const replies = loadReplies();
    const filteredReplies = replies.filter(r => r.faculty_email !== email);
    saveReplies(filteredReplies);

    return deletedUser;
}

function displayUsers(users) {
    if (users.length === 0) {
        console.log('No users found.');
        return;
    }

    console.log('\n' + '='.repeat(80));
    console.log(`USERS (${users.length} total)`);
    console.log('='.repeat(80));

    users.forEach((user, index) => {
        console.log(`\n[${index + 1}] User ID: ${user.id}`);
        console.log(`    Name: ${user.name}`);
        console.log(`    Email: ${user.email}`);
        console.log(`    Role: ${user.role.toUpperCase()}`);
        console.log(`    Created: ${new Date(user.created_at).toLocaleString()}`);
    });

    console.log('\n' + '='.repeat(80) + '\n');
}

function displayStats() {
    const users = loadUsers();
    const feedbacks = loadFeedbacks();
    const replies = loadReplies();

    console.log('\n' + '='.repeat(80));
    console.log('DATABASE STATISTICS');
    console.log('='.repeat(80));
    console.log(`Total Students: ${users.students.length}`);
    console.log(`Total Teachers/Faculty: ${users.teachers.length}`);
    console.log(`Total Users: ${users.students.length + users.teachers.length}`);
    console.log(`Total Feedbacks: ${feedbacks.length}`);
    console.log(`Total Replies: ${replies.length}`);
    console.log('='.repeat(80) + '\n');
}

module.exports = {
    initDatabase,
    addUser,
    getUserByEmail,
    getAllUsers,
    updateUser,
    deleteUser,
    displayUsers,
    displayStats,
    loadUsers,
    loadFeedbacks,
    loadReplies,
    saveUsers,
    saveFeedbacks,
    saveReplies
};
