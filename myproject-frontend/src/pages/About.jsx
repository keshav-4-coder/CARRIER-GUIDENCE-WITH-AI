export default function About() {
  return (
    <section className="page">
      <h1>About PathFinders</h1>
      <p className="lead">
        Many students in Nepal pick a course because a friend did, or because it was the one they’d heard of. With
        PathFinders, anyone with a phone can talk their options through first.
      </p>
      <p>
        The AI mentor can be wrong about fees, dates and cut-off marks, so check those with the college or licensing
        body before you decide.
      </p>
      <h2>Who runs it</h2>
      <div className="runner">
        <img src={import.meta.env.BASE_URL + 'K.png'} alt="" width="120" height="120" loading="lazy" />
        <p>
          I’m <a href="https://my-portfolio-two-omega-p34vmzg3ie.vercel.app">Keshav Thapa</a>, a computer science and
          AI student in Kathmandu. PathFinders began as a university group project, where I was the full-stack
          developer. I update and run it now.
        </p>
      </div>
    </section>
  )
}
