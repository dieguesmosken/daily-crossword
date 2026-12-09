/* Configuração do Firebase (Firestore) — dados compartilhados do site.
 *
 * COMO PREENCHER:
 *  1. Crie um projeto no Firebase Console (https://console.firebase.google.com).
 *  2. Em "Project settings" > "Your apps" > Web app, copie o firebaseConfig.
 *  3. Cole os valores abaixo, substituindo os placeholders.
 *  4. No Firestore, crie o banco em modo de produção e ajuste as regras
 *     (exemplo em README.md) para permitir leitura pública e escrita
 *     limitada às coleções `stats` e `leaderboard`.
 *
 * ENQUANTO ESTIVER COM PLACEHOLDER, o site funciona 100% no modo só-local:
 * o progresso fica salvo no navegador de cada visitante e o ranking
 * compartilhado fica oculto. Nada quebra.
 */
window.TEYO_FIREBASE_CONFIG = {
  apiKey: "SUA_API_KEY_AQUI",
  authDomain: "SEU_PROJETO.firebaseapp.com",
  projectId: "SEU_PROJETO",
  storageBucket: "SEU_PROJETO.appspot.com",
  messagingSenderId: "SEU_SENDER_ID",
  appId: "SEU_APP_ID"
};
