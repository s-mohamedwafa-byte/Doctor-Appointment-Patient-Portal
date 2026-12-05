
PRAGMA foreign_keys = ON;

-- 1. Users
CREATE TABLE IF NOT EXISTS Users (
    userId INTEGER PRIMARY KEY AUTOINCREMENT,
    fullName TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    passwordHash TEXT NOT NULL,
    phoneNumber TEXT,
    role TEXT NOT NULL CHECK (role IN ('patient', 'doctor', 'admin')),
    accountStatus TEXT NOT NULL DEFAULT 'active'
        CHECK (accountStatus IN ('active', 'inactive'))
);

-- 2. Patient Profiles
CREATE TABLE IF NOT EXISTS PatientProfiles (
    patientId INTEGER PRIMARY KEY,
    dateOfBirth TEXT,
    address TEXT,
    FOREIGN KEY (patientId) REFERENCES Users(userId)
);

-- 3. Doctor Profiles
CREATE TABLE IF NOT EXISTS DoctorProfiles (
    doctorId INTEGER PRIMARY KEY,
    specialization TEXT NOT NULL,
    description TEXT,
    FOREIGN KEY (doctorId) REFERENCES Users(userId)
);

-- 4. Availability Slots
CREATE TABLE IF NOT EXISTS AvailabilitySlots (
    slotId INTEGER PRIMARY KEY AUTOINCREMENT,
    doctorId INTEGER NOT NULL,
    date TEXT NOT NULL,
    startTime TEXT NOT NULL,
    endTime TEXT NOT NULL,
    isAvailable INTEGER NOT NULL DEFAULT 1
        CHECK (isAvailable IN (0, 1)),
    UNIQUE (doctorId, date, startTime, endTime),
    FOREIGN KEY (doctorId) REFERENCES DoctorProfiles(doctorId),
    CHECK (endTime > startTime)
);

-- 5. Appointments
CREATE TABLE IF NOT EXISTS Appointments (
    appointmentId INTEGER PRIMARY KEY AUTOINCREMENT,
    patientId INTEGER NOT NULL,
    doctorId INTEGER NOT NULL,
    slotId INTEGER UNIQUE,
    date TEXT NOT NULL,
    startTime TEXT NOT NULL,
    endTime TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK (status IN ('scheduled', 'confirmed', 'completed', 'cancelled')),
    FOREIGN KEY (patientId) REFERENCES PatientProfiles(patientId),
    FOREIGN KEY (doctorId) REFERENCES DoctorProfiles(doctorId),
    FOREIGN KEY (slotId) REFERENCES AvailabilitySlots(slotId)
);

-- 6. Medical History Entries
CREATE TABLE IF NOT EXISTS MedicalHistoryEntries (
    historyId INTEGER PRIMARY KEY AUTOINCREMENT,
    patientId INTEGER NOT NULL,
    recordedAt TEXT NOT NULL,
    details TEXT NOT NULL,
    FOREIGN KEY (patientId) REFERENCES PatientProfiles(patientId)
);

-- 7. Prescriptions
CREATE TABLE IF NOT EXISTS Prescriptions (
    prescriptionId INTEGER PRIMARY KEY AUTOINCREMENT,
    patientId INTEGER NOT NULL,
    doctorId INTEGER NOT NULL,
    creationDate TEXT NOT NULL,
    instructions TEXT,
    FOREIGN KEY (patientId) REFERENCES PatientProfiles(patientId),
    FOREIGN KEY (doctorId) REFERENCES DoctorProfiles(doctorId)
);

-- 8. Medication Items
CREATE TABLE IF NOT EXISTS MedicationItems (
    medicationId INTEGER PRIMARY KEY AUTOINCREMENT,
    prescriptionId INTEGER NOT NULL,
    medicationName TEXT NOT NULL,
    dosage TEXT NOT NULL,
    frequency TEXT NOT NULL,
    duration TEXT NOT NULL,
    instructions TEXT,
    FOREIGN KEY (prescriptionId)
        REFERENCES Prescriptions(prescriptionId)
);
