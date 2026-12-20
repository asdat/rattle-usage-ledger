include!("../build/usage.rs");
fn main() {
    let grid = [0u64, 1, 2, u64::MAX - 1, u64::MAX];
    let mut count = 0;
    for stream in grid {
        for last in grid {
            for total in grid {
                for sealed in grid {
                    for source in grid {
                        for seq in grid {
                            for reading in grid {
                                for finish in grid {
                                    let expected = match reading.checked_sub(total) {
                                        Some(d)
                                            if stream != 0
                                                && stream == source
                                                && seq > last
                                                && sealed == 0
                                                && matches!(finish, 0 | 1) =>
                                        {
                                            (seq, reading, finish, d, 1)
                                        }
                                        _ => (last, total, sealed, 0, 0),
                                    };
                                    assert_eq!(
                                        step(
                                            stream, last, total, sealed, source, seq, reading,
                                            finish
                                        ),
                                        expected
                                    );
                                    count += 1;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    println!("{count} reference cases passed");
}
