// Portal settings shown on the home page. Change these to your real values.
// Nothing secret goes here: everything in the frontend is visible to the browser.

// The application deadline and the number of scholarships are no longer set here:
// admins change them on the dashboard (stored in the database, see src/settings.js).

export const ELIGIBILITY = [
  'You must be a currently enrolled student of this university.',
  'Sign up with your official university e-mail address.',
  'Merit based: minimum CGPA of 3.00 with no failed courses.',
  'Need based: proof of family income and a recent bank statement.',
  'Only one application per student. University data cannot be edited.',
  'When applications close, merit seats go to the highest CGPA and need based seats to the lowest family income.',
]

export const DOCUMENTS = {
  merit_based: {
    id_card: 'CNIC / B-Form',
    transcript: 'University transcript',
    domicile: 'Domicile',
    photo: 'Passport-size photo',
    intermediate_result: 'Intermediate result card',
  },
  need_based: {
    id_card: 'CNIC / B-Form',
    financial_assistance: 'Financial assistance form',
    domicile: 'Domicile',
    transcript: 'University transcript',
    bank_statement: 'Bank statement',
    photo: 'Passport-size photo',
  },
}

export const TYPE_LABELS = { merit_based: 'Merit based', need_based: 'Need based' }

export const STATUS_LABELS = {
  pending: 'Submitted',   // before the deadline; results are worked out at the deadline
  under_review: 'Under review',
  approved: 'Approved',
  rejected: 'Rejected',
  cancelled: 'Cancelled',
}
