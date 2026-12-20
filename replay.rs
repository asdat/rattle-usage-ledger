include!("build/usage.rs");
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<u64> = std::env::args()
        .skip(1)
        .map(|s| s.parse())
        .collect::<Result<_, _>>()?;
    if args.len() != 1 || args[0] == 0 {
        return Err("expected a positive stream key".into());
    }
    let (mut last, mut total, mut sealed) = (0, 0, 0);
    for line in std::io::stdin().lines() {
        let line = line?;
        let row: [u64; 4] = line
            .split_whitespace()
            .map(|s| s.parse())
            .collect::<Result<Vec<_>, _>>()?
            .try_into()
            .map_err(|_| "expected 4 fields")?;
        let [source, seq, reading, finish] = row;
        let (high, value, closed, delta, ok) =
            step(args[0], last, total, sealed, source, seq, reading, finish);
        (last, total, sealed) = (high, value, closed);
        println!("ok={ok} last={last} total={total} delta={delta} sealed={sealed}");
    }
    Ok(())
}
