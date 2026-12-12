// Portal settings shown on the home page. Change these to your real values.
// Nothing secret goes here: everything in the frontend is visible to the browser.

// Last date to apply (local time of the browser). The countdown counts down to this.
export const APPLICATION_DEADLINE = '2027-01-31T23:59:59'

export const ELIGIBILITY = [
  'You must be a currently enrolled student of this university.',
  'Sign up with your official university e-mail address.',
  'Merit based: minimum CGPA of 3.00 with no failed courses.',
  'Need based: proof of family income and a recent bank statement.',
  'Only one application per student. University data cannot be edited.',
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
  pending: 'Pending',
  under_review: 'Under review',
  approved: 'Approved',
  rejected: 'Rejected',
}
