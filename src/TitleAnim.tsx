export default function TitleAnim() {
  const spriteUrl = `${import.meta.env.BASE_URL}fx/bus-sprite.png`;

  return (
    <div className="bus-strip" aria-hidden="true">
      <div className="bus-runner">
        <div className="bus-sprite" style={{ backgroundImage: `url("${spriteUrl}")` }} />
      </div>
    </div>
  );
}
