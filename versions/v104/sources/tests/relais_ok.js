// Seule requête permise (v92) : le relais, à son adresse exacte, sans rien ajouté, puis la réponse de Google. Toute autre requête est une erreur.
const A = require('../relais.json').adresse;
module.exports = r => r.method() === 'GET' && !r.postData() && ((A && r.url() === A) || (A && r.url().startsWith('https://script.googleusercontent.com/macros/echo?') && r.redirectedFrom()?.url() === A));
