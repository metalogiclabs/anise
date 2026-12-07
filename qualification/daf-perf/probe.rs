use anise::naif::SPK;
use bytes::Bytes;
use std::{env, fs, hint::black_box, time::Instant};

#[cfg(feature = "conversion")]
fn convert(input: &str, output: &str) {
    use anise::naif::{daf::convert_daf_endianness, Endian};
    let bytes = fs::read(input).unwrap();
    let converted = convert_daf_endianness(&bytes, Endian::Big).unwrap();
    fs::write(output, converted).unwrap();
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let mode = args[1].as_str();
    let path = &args[2];
    #[cfg(feature = "conversion")]
    if mode == "convert" {
        convert(path, &args[3]);
        return;
    }
    if mode == "equivalence" {
        let native = fs::read(path).unwrap();
        let foreign = SPK::load(&args[3]).unwrap();
        assert_eq!(native.as_slice(), foreign.bytes.as_ref());
        println!("normalized foreign bytes identical to native");
        return;
    }
    let checksum: u32 = args[3].parse().unwrap();
    let size = fs::metadata(path).unwrap().len();
    let source = if mode == "parse" || mode == "checked" {
        Some(Bytes::from(fs::read(path).unwrap()))
    } else {
        None
    };
    let start = Instant::now();
    let daf = match mode {
        "parse" => SPK::parse(black_box(source.unwrap())).unwrap(),
        "checked" => SPK::check_then_parse(black_box(source.unwrap()), checksum).unwrap(),
        "load" => SPK::load(black_box(path)).unwrap(),
        "load-checked" => SPK::load_with_check(black_box(path), checksum).unwrap(),
        _ => panic!("unsupported mode"),
    };
    let ns = start.elapsed().as_nanos();
    assert_eq!(daf.bytes.len() as u64, size);
    assert_eq!(&daf.bytes[88..96], b"LTL-IEEE");
    black_box(&daf);
    println!("{{\"bytes\":{size},\"elapsed_ns\":{ns}}}");
}
