export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body style={{fontFamily:'ui-sans-serif', maxWidth:960, margin:'0 auto', padding:'24px'}}>
        <h1>NotesGen — AI Notes Generator</h1>
        <p style={{opacity:0.8}}>Upload a PDF → get crisp notes.</p>
        {children}
        <footer style={{marginTop:48, opacity:0.6}}>
          <hr/><small>Frontend dev server on :3000 · Backend expected on :8000</small>
        </footer>
      </body>
    </html>
  );
}
