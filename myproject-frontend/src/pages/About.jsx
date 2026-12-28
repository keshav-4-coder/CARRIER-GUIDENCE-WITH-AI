const team = [
  { name: 'Aashish Shrestha', role: 'AI and language processing', photo: 'A.png' },
  { name: 'Keshav Thapa', role: 'Full-stack development', photo: 'K.png' },
  { name: 'Bidhan K.C.', role: 'Backend', photo: 'B.png' },
]

export default function About() {
  return (
    <section className="page">
      <h1>About PathFinders</h1>
      <p className="lead">
        Many students in Nepal pick a course because a friend did, or because it was the one they’d heard of. We
        built PathFinders so anyone with a phone can talk their options through first.
      </p>
      <p>
        The AI mentor runs on Claude. It can be wrong about fees, dates and cut-off marks, so check those with the
        college or licensing body before you decide.
      </p>
      <h2>The team</h2>
      <ul className="team">
        {team.map((person) => (
          <li key={person.name}>
            <img src={import.meta.env.BASE_URL + person.photo} alt="" loading="lazy" />
            <h3>{person.name}</h3>
            <p>{person.role}</p>
          </li>
        ))}
      </ul>
    </section>
  )
}
