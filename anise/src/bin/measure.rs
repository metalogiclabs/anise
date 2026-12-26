use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
use anise::naif::{Endian, daf::{DAF, convert_daf_endianness, swap_ordered}, spk::summary::SPKSummaryRecord, pck::BPCSummaryRecord};
static N: AtomicUsize = AtomicUsize::new(0);
struct Counter;
#[global_allocator]
static A: Counter = Counter;
unsafe impl GlobalAlloc for Counter {
    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
        N.fetch_add(1, Relaxed);
        unsafe { System.alloc(l) }
    }
    unsafe fn dealloc(&self, p:*mut u8, l:Layout) { unsafe { System.dealloc(p,l) } }
}
fn main() {
    for path in std::env::args().skip(1) {
        let input = std::fs::read(&path).unwrap();
        let native = convert_daf_endianness(&input, Endian::Little).unwrap();
        let foreign = convert_daf_endianness(&input, Endian::Big).unwrap();
        // Reorder complete descriptor/name pairs while leaving their data in place.
        let mut reordered = native.clone();
        let first = u32::from_le_bytes(native[76..80].try_into().unwrap()) as usize;
        let start = (first - 1) * 1024;
        let n = f64::from_le_bytes(native[start+16..start+24].try_into().unwrap());
        if n >= 2.0 && path.ends_with(".bsp") {
            for offset in [start+24,start+1024] {
                for i in 0..40 { reordered.swap(offset+i,offset+i+40); }
            }
            let big = convert_daf_endianness(&reordered,Endian::Big).unwrap();
            assert_eq!(convert_daf_endianness(&big,Endian::Little).unwrap(),reordered);
            let parsed = DAF::<SPKSummaryRecord>::parse(bytes::Bytes::from(big.clone())).unwrap();
            assert_eq!(&parsed.bytes[..],&reordered);
            let mut buf = big;
            let r=swap_ordered(&mut buf,Endian::Little);
            println!("REORDER {path} native_parse=ok standard_roundtrip=ok ordered={r:?}");
            assert!(r.is_err());
        }
        for (src,dst,to) in [(&native,&foreign,Endian::Big),(&foreign,&native,Endian::Little)] {
            let mut buf=src.clone();
            N.store(0,Relaxed);
            let reference=convert_daf_endianness(src,to).unwrap();
            let standard=N.load(Relaxed);
            assert_eq!(&reference,dst);
            N.store(0,Relaxed);
            let r=swap_ordered(&mut buf,to);
            let inplace=N.load(Relaxed);
            println!("PROBE {path} {to:?} standard={standard} in_place={inplace} result={r:?}");
            if r.is_ok(){ assert_eq!(&buf,dst); assert_eq!(inplace,0); }
            let bytes=bytes::Bytes::from(src.clone());
            N.store(0,Relaxed);
            let result=if path.ends_with(".bpc") {
                DAF::<BPCSummaryRecord>::parse(bytes).unwrap().bytes
            } else { DAF::<SPKSummaryRecord>::parse(bytes).unwrap().bytes };
            let total=N.load(Relaxed);
            assert_eq!(&result[..],&native[..]);
            println!("PARSE {path} input_native={} allocations={total}",to==Endian::Big);
        }
    }
}