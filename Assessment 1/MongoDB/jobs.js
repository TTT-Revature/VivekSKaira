use job_portal
switched to db job_portal
db.jobs.insertMany([
    {
        _id: "J1",
        title: "Python Backend Developer",
        company: "Finlytics",
        location: "Chennai",
        skills: ["python", "django", "mysql", "docker"],
        min_exp: 2,
        salary_lpa: [8, 14],
        open: true
    },
    {
        _id: "J2",
        title: "Data Engineer",
        company: "Datawise",
        location: "Bengaluru",
        skills: ["python", "sql", "spark", "mongodb"],
        min_exp: 3,
        salary_lpa: [12, 20],
        open: true
    },
    {
        _id: "J3",
        title: "MERN Stack Developer",
        company: "Shopverse",
        location: "Chennai",
        skills: ["mongodb", "express", "react", "node"],
        min_exp: 1,
        salary_lpa: [6, 10],
        open: true
    },
    {
        _id: "J4",
        title: "DBA - MySQL",
        company: "Finlytics",
        location: "Hyderabad",
        skills: ["mysql", "linux", "backup"],
        min_exp: 5,
        salary_lpa: [15, 22],
        open: false
    }
])
{
  acknowledged: true,
  insertedIds: {
    '0': 'J1',
    '1': 'J2',
    '2': 'J3',
    '3': 'J4'
  }
}
db.candidates.insertMany([
    {
        _id: "K1",
        name: "Ajay",
        exp: 3,
        city: "Chennai",
        skills: ["python", "django", "mysql", "git"]
    },
    {
        _id: "K2",
        name: "Bala",
        exp: 4,
        city: "Bengaluru",
        skills: ["python", "sql", "spark", "airflow"]
    },
    {
        _id: "K3",
        name: "Celina",
        exp: 1,
        city: "Chennai",
        skills: ["mongodb", "react", "node", "express"]
    },
    {
        _id: "K4",
        name: "Dev",
        exp: 6,
        city: "Hyderabad",
        skills: ["mysql", "linux", "python"]
    }
])
{
  acknowledged: true,
  insertedIds: {
    '0': 'K1',
    '1': 'K2',
    '2': 'K3',
    '3': 'K4'
  }
}
db.jobs.createIndex({title: "text", skills: "text"})
title_text_skills_text
db.jobs.find({open: true, skills: {$all: ["python", "mysql"]}})
{
  _id: 'J1',
  title: 'Python Backend Developer',
  company: 'Finlytics',
  location: 'Chennai',
  skills: [
    'python',
    'django',
    'mysql',
    'docker'
  ],
  min_exp: 2,
  salary_lpa: [
    8,
    14
  ],
  open: true
}
db.jobs.find({open: true, skills: {$in: ["mongodb", "react"]}})
{
  _id: 'J2',
  title: 'Data Engineer',
  company: 'Datawise',
  location: 'Bengaluru',
  skills: [
    'python',
    'sql',
    'spark',
    'mongodb'
  ],
  min_exp: 3,
  salary_lpa: [
    12,
    20
  ],
  open: true
}
{
  _id: 'J3',
  title: 'MERN Stack Developer',
  company: 'Shopverse',
  location: 'Chennai',
  skills: [
    'mongodb',
    'express',
    'react',
    'node'
  ],
  min_exp: 1,
  salary_lpa: [
    6,
    10
  ],
  open: true
}
db.jobs.find({open: true, "salary_lpa.0": {$gte: 10}})
{
  _id: 'J2',
  title: 'Data Engineer',
  company: 'Datawise',
  location: 'Bengaluru',
  skills: [
    'python',
    'sql',
    'spark',
    'mongodb'
  ],
  min_exp: 3,
  salary_lpa: [
    12,
    20
  ],
  open: true
}
