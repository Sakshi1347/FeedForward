
const { program } = require('commander');
const db = require('./database.js');
const { v4: uuidv4 } = require('uuid');

db.initDatabase();

program
    .command('view-users')
    .description('View all users (students and/or teachers)')
    .option('-r, --role <role>', 'Filter by role (student, faculty, all)', 'all')
    .action((options) => {
        const users = db.getAllUsers(options.role);
        db.displayUsers(users);
    });

program
    .command('view-students')
    .description('View all students')
    .action(() => {
        const users = db.getAllUsers('student');
        db.displayUsers(users);
    });

program
    .command('view-teachers')
    .description('View all teachers/faculty')
    .action(() => {
        const users = db.getAllUsers('faculty');
        db.displayUsers(users);
    });


program
    .command('add-user')
    .description('Add a new user (student or teacher)')
    .requiredOption('-n, --name <name>', 'Name of the user')
    .requiredOption('-e, --email <email>', 'Email of the user')
    .requiredOption('-p, --password <password>', 'Password for the user')
    .requiredOption('-r, --role <role>', 'Role of the user (student or faculty)')
    .action((options) => {
        try {
            const userId = uuidv4();
            const user = db.addUser(userId, options.role, options.name, options.email, options.password);
            console.log(`\n Successfully added ${options.role}: ${user.name} (${user.email})\n`);
        } catch (error) {
            console.error(`\n Error: ${error.message}\n`);
            process.exit(1);
        }
    });

program
    .command('update-user')
    .description('Update user details')
    .requiredOption('-e, --email <email>', 'Email of the user to update')
    .requiredOption('-r, --role <role>', 'Role of the user (student or faculty)')
    .option('-n, --name <name>', 'New name for the user')
    .option('--new-email <newEmail>', 'New email for the user')
    .option('-p, --password <password>', 'New password for the user')
    .action((options) => {
        try {
            if (!options.name && !options.newEmail && !options.password) {
                console.error('\n Error: At least one update field (--name, --new-email, or --password) must be provided\n');
                process.exit(1);
            }

            const updates = {};
            if (options.name) updates.name = options.name;
            if (options.newEmail) updates.newEmail = options.newEmail;
            if (options.password) updates.password = options.password;

            const user = db.updateUser(options.email, options.role, updates);
            console.log(`\n Successfully updated user: ${user.name} (${user.email})\n`);
        } catch (error) {
            console.error(`\n Error: ${error.message}\n`);
            process.exit(1);
        }
    });

program
    .command('delete-user')
    .description('Delete a user by email and role')
    .requiredOption('-e, --email <email>', 'Email of the user to delete')
    .requiredOption('-r, --role <role>', 'Role of the user (student or faculty)')
    .action((options) => {
        try {
            const user = db.deleteUser(options.email, options.role);
            console.log(`\n Successfully deleted user: ${user.name} (${user.email})\n`);
        } catch (error) {
            console.error(`\n Error: ${error.message}\n`);
            process.exit(1);
        }
    });

program
    .command('stats')
    .description('View database statistics')
    .action(() => {
        db.displayStats();
    });

program.parse(process.argv);

if (!process.argv.slice(2).length) {
    program.outputHelp();
}
