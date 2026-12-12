<script setup>
// The data fetched from the university records. Shown read-only:
// the student cannot change anything that was fetched.
defineProps({ record: { type: Object, required: true } })

const FIELDS = [
  ['full_name', 'Full name'],
  ['father_name', "Father's name"],
  ['roll_no', 'Roll number'],
  ['university_email', 'University e-mail'],
  ['dob', 'Date of birth'],
  ['gender', 'Gender'],
  ['phone_number', 'Phone number'],
  ['department', 'Department'],
  ['degree_program', 'Degree program'],
  ['current_semester', 'Current semester'],
  ['cgpa', 'CGPA'],
  ['enrollment_year', 'Enrollment year'],
]

function show(key, value) {
  if (value === null || value === undefined || value === '') return '—'
  if (key === 'cgpa') return Number(value).toFixed(2)
  return value
}
</script>

<template>
  <div class="readonly-grid">
    <label v-for="[key, label] in FIELDS" :key="key">
      {{ label }}
      <input :value="show(key, record[key])" readonly tabindex="-1" class="readonly" />
    </label>
  </div>
</template>
