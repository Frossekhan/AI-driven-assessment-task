function setOutput(data) {
  document.getElementById('output').textContent =
    typeof data === 'string' ? data : JSON.stringify(data, null, 2);
}

function getCandidateId() {
  const val = document.getElementById('candidateId').value;
  return val ? Number(val) : null;
}

// ---- Health ----
document.getElementById('healthBtn').addEventListener('click', async () => {
  const res = await fetch('/health');
  const data = await res.json();
  document.getElementById('healthResult').textContent = JSON.stringify(data);
  setOutput(data);
});

// ---- Upload Resume ----
document.getElementById('uploadBtn').addEventListener('click', async () => {
  const input = document.getElementById('fileInput');
  if (!input.files.length) {
    alert('Choose a PDF file first');
    return;
  }
  const file = input.files[0];
  const fd = new FormData();
  fd.append('file', file, file.name);
  document.getElementById('uploadResult').textContent = 'Uploading...';
  try {
    const res = await fetch('/api/resumes/upload', { method: 'POST', body: fd });
    const data = await res.json();
    document.getElementById('uploadResult').textContent = res.ok
      ? 'Uploaded: ' + JSON.stringify(data)
      : 'Error: ' + JSON.stringify(data);
    if (res.ok && data.candidate_id) {
      document.getElementById('candidateId').value = data.candidate_id;
    }
    setOutput(data);
  } catch (e) {
    document.getElementById('uploadResult').textContent = 'Upload failed';
    setOutput(e.toString());
  }
});

// ---- Interview: Start ----
let currentQuestionId = null;

document.getElementById('startInterviewBtn').addEventListener('click', async () => {
  const candidate_id = getCandidateId();
  if (!candidate_id) {
    alert('Enter a Candidate ID first (upload a resume to get one)');
    return;
  }
  document.getElementById('questionResult').textContent = 'Starting interview...';
  try {
    const res = await fetch('/api/interview/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ candidate_id }),
    });
    const data = await res.json();
    if (res.ok) {
      currentQuestionId = data.question_id;
      document.getElementById('questionResult').textContent = 'Q: ' + data.question;
    } else {
      document.getElementById('questionResult').textContent = 'Error: ' + JSON.stringify(data);
    }
    setOutput(data);
  } catch (e) {
    document.getElementById('questionResult').textContent = 'Failed to start interview';
    setOutput(e.toString());
  }
});

// ---- Interview: Submit Answer ----
document.getElementById('submitAnswerBtn').addEventListener('click', async () => {
  const candidate_id = getCandidateId();
  const answer = document.getElementById('answerInput').value.trim();
  if (!candidate_id) {
    alert('Enter a Candidate ID first');
    return;
  }
  if (!currentQuestionId) {
    alert('Start the interview first to get a question');
    return;
  }
  if (!answer) {
    alert('Type an answer first');
    return;
  }
  document.getElementById('answerResult').textContent = 'Submitting...';
  try {
    const res = await fetch('/api/interview/answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ candidate_id, question_id: currentQuestionId, answer }),
    });
    const data = await res.json();
    if (res.ok) {
      currentQuestionId = data.next_question_id;
      document.getElementById('answerResult').textContent =
        'Evaluation: ' + JSON.stringify(data.evaluation) + '\nNext question: ' + data.next_question;
      document.getElementById('answerInput').value = '';
    } else {
      document.getElementById('answerResult').textContent = 'Error: ' + JSON.stringify(data);
    }
    setOutput(data);
  } catch (e) {
    document.getElementById('answerResult').textContent = 'Failed to submit answer';
    setOutput(e.toString());
  }
});

// ---- Interview: History ----
document.getElementById('historyBtn').addEventListener('click', async () => {
  const candidate_id = getCandidateId();
  if (!candidate_id) {
    alert('Enter a Candidate ID first');
    return;
  }
  try {
    const res = await fetch(`/api/interview/${candidate_id}/history`);
    const data = await res.json();
    document.getElementById('questionResult').textContent = res.ok
      ? 'History loaded (see Raw Output below)'
      : 'Error: ' + JSON.stringify(data);
    setOutput(data);
  } catch (e) {
    setOutput(e.toString());
  }
});

// ---- Technical: Start ----
let currentProblemId = null;

document.getElementById('startTechBtn').addEventListener('click', async () => {
  const candidate_id = getCandidateId();
  if (!candidate_id) {
    alert('Enter a Candidate ID first');
    return;
  }
  document.getElementById('problemResult').textContent = 'Loading problem...';
  try {
    const res = await fetch('/api/technical/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ candidate_id }),
    });
    const data = await res.json();
    if (res.ok) {
      currentProblemId = data.problem_id;
      document.getElementById('problemResult').textContent = 'Problem: ' + data.problem;
    } else {
      document.getElementById('problemResult').textContent = 'Error: ' + JSON.stringify(data);
    }
    setOutput(data);
  } catch (e) {
    document.getElementById('problemResult').textContent = 'Failed to start technical problem';
    setOutput(e.toString());
  }
});

// ---- Technical: Submit Solution ----
document.getElementById('submitSolutionBtn').addEventListener('click', async () => {
  const candidate_id = getCandidateId();
  const solution = document.getElementById('solutionInput').value.trim();
  if (!candidate_id) {
    alert('Enter a Candidate ID first');
    return;
  }
  if (!currentProblemId) {
    alert('Start a technical problem first');
    return;
  }
  if (!solution) {
    alert('Type a solution first');
    return;
  }
  document.getElementById('solutionResult').textContent = 'Submitting...';
  try {
    const res = await fetch('/api/technical/answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ candidate_id, problem_id: currentProblemId, solution }),
    });
    const data = await res.json();
    document.getElementById('solutionResult').textContent = res.ok
      ? 'Scores: ' + JSON.stringify(data.scores)
      : 'Error: ' + JSON.stringify(data);
    setOutput(data);
  } catch (e) {
    document.getElementById('solutionResult').textContent = 'Failed to submit solution';
    setOutput(e.toString());
  }
});

// ---- Final Assessment ----
document.getElementById('assessmentBtn').addEventListener('click', async () => {
  const candidate_id = getCandidateId();
  if (!candidate_id) {
    alert('Enter a Candidate ID first');
    return;
  }
  document.getElementById('assessmentResult').textContent = 'Loading...';
  try {
    const res = await fetch(`/api/assessment/${candidate_id}`);
    const data = await res.json();
    document.getElementById('assessmentResult').textContent = res.ok
      ? JSON.stringify(data, null, 2)
      : 'Error: ' + JSON.stringify(data);
    setOutput(data);
  } catch (e) {
    document.getElementById('assessmentResult').textContent = 'Failed to load assessment';
    setOutput(e.toString());
  }
});

// ---- Rank Candidates ----
document.getElementById('rankBtn').addEventListener('click', async () => {
  const job_description = document.getElementById('jobDescInput').value.trim();
  if (!job_description) {
    alert('Enter a job description first');
    return;
  }
  document.getElementById('rankResult').textContent = 'Ranking...';
  try {
    const res = await fetch('/api/ranking/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ job_description }),
    });
    const data = await res.json();
    document.getElementById('rankResult').textContent = res.ok
      ? JSON.stringify(data, null, 2)
      : 'Error: ' + JSON.stringify(data);
    setOutput(data);
  } catch (e) {
    document.getElementById('rankResult').textContent = 'Failed to rank candidates';
    setOutput(e.toString());
  }
});

