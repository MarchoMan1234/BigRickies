import axios from "axios";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export const submitQuote = (payload) => axios.post(`${API}/quotes`, payload).then((r) => r.data);

const adminHeaders = (passcode) => ({ headers: { "X-Admin-Passcode": passcode } });

export const adminLogin = (passcode) => axios.post(`${API}/admin/login`, { passcode }).then((r) => r.data);
export const fetchQuotes = (passcode, status) =>
  axios.get(`${API}/admin/quotes`, { ...adminHeaders(passcode), params: status ? { status } : {} }).then((r) => r.data);
export const updateQuoteStatus = (passcode, id, status) =>
  axios.patch(`${API}/admin/quotes/${id}/status`, { status }, adminHeaders(passcode)).then((r) => r.data);
export const deleteQuote = (passcode, id) => axios.delete(`${API}/admin/quotes/${id}`, adminHeaders(passcode));
