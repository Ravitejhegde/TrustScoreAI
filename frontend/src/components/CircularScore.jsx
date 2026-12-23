function CircularScore({ score, risk }) {
  if (score === undefined) {
    return null;
  }

  return (
    <div className="circleContainer" data-risk={risk}>
      <div
        className="circle"
        style={{ "--pct": score }}
        role="img"
        aria-label={`Trust score ${score} out of 100`}
      >
        <div className="circleInner">
          <strong>{score}</strong>
          <span>/100</span>
        </div>
      </div>

      <h2>{risk}</h2>
    </div>
  );
}

export default CircularScore;
