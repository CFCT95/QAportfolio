import knex from 'knex'

const createKnexInstance = (host) => knex({
    client: 'mysql2',
    connection: {
        host,
        user: process.env.DBUSER,
        password: process.env.DBPASSWORD,
        database: process.env.DBNAME,
        dateStrings: true,
        charset: 'utf8mb4'
    },
    debug: (process.env.NODE_ENV !== 'production')
})

export const improveRead = createKnexInstance(process.env.DBHOST_READ)
export const improveWrite = createKnexInstance(process.env.DBHOST)

export const improveClose = () => improve.destroy()
export const improveReadClose = () => improveRead.destroy()
export const improveWriteClose = () => improveWrite.destroy()