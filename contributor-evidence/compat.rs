use anise::naif::daf::{NAIFDataSet, datatypes::LagrangeSetType8};
use anise::prelude::*;
use hifitime::{Duration, Epoch};

#[test]
fn native_and_foreign_checksums() {
    for path in ["../data/gmat-hermite.bsp","../data/gmat-hermite-big-endian.bsp"] {
        let b = bytes::Bytes::from(std::fs::read(path).unwrap());
        let file = crc32fast::hash(&b);
        let checked = SPK::check_then_parse(b.clone(), file).unwrap();
        let loaded = SPK::load_with_check(path,file).unwrap();
        assert_eq!(checked.bytes,loaded.bytes);
        let resident = crc32fast::hash(&checked.bytes);
        assert_eq!(checked.crc32,Some(resident));
        if file==resident {assert_eq!(b.as_ptr(),checked.bytes.as_ptr());}
        else {assert!(SPK::load_with_check(path,resident).is_err());}
        println!("{path} file={file} resident={resident}");
        for _ in 0..3 { loaded.scrub().unwrap(); }
        let mut changed=loaded.to_mutable();
        changed.bytes[100] ^= 1;
        assert!(changed.scrub().is_err());
        changed.bytes[100] ^= 1;
        changed.scrub().unwrap();
    }
}

#[test]
fn type8_public_fields_and_precision_boundary() {
    let spk=SPK::load("/tmp/di-little.bsp").unwrap();
    for (et,x) in [(173686107.,366904.96607056895),(173728849.,-785.585968496603),(173771592.,-368484.1571086923)] {
        let (summary,idx,n)=spk.summary_from_id_at_epoch(-140,et).unwrap();
        let LagrangeSetType8 {first_state_epoch,step_size,degree,num_records,record_data}=spk.nth_data::<LagrangeSetType8>(idx,n).unwrap();
        let _: Epoch=first_state_epoch;
        let _: Duration=step_size;
        assert_eq!(record_data.len(),num_records*6);
        let a=LagrangeSetType8 {first_state_epoch,step_size,degree,num_records,record_data};
        let state=a.evaluate(et,summary,true).unwrap();
        let bits:Vec<_>=state.0.iter().chain(state.1.iter()).map(|v|v.to_bits()).collect();
        println!("standalone-bits {et} {bits:?}");
        println!("direct ET={et} step={:.16} delta_x_mm={:.9}",step_size.to_seconds(),(state.0.x-x)*1e6);
    }
}
