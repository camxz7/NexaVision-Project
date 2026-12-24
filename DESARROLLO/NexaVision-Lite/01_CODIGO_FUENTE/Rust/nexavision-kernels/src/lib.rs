//! Prototype pre-processing kernel. No runtime integration in 0.6.9.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Light { Normal, Low, Infrared }

/// Enhance low-light RGBA pixels in place; preserve alpha and reject bad sizes.
pub fn enhance_rgba(data: &mut [u8], mode: Light) -> Result<(), &'static str> {
    if data.len() % 4 != 0 { return Err("expected RGBA pixels"); }
    if mode != Light::Low || data.is_empty() { return Ok(()); }
    let mean = data.chunks_exact(4).map(|p| {
        0.2126 * f64::from(p[0]) + 0.7152 * f64::from(p[1]) + 0.0722 * f64::from(p[2])
    }).sum::<f64>() / (data.len() / 4) as f64;
    let gamma = if mean < 65.0 { 0.55 } else if mean < 120.0 { 0.8 } else { 1.0 };
    if gamma == 1.0 { return Ok(()); }
    let mut lut = [0u8; 256];
    for (i, v) in lut.iter_mut().enumerate() {
        *v = (255.0 * (i as f64 / 255.0).powf(gamma)).round() as u8;
    }
    for p in data.chunks_exact_mut(4) {
        for v in &mut p[..3] { *v = lut[*v as usize]; }
    }
    Ok(())
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn darkness() {let mut p=[20,20,20,123];enhance_rgba(&mut p,Light::Low).unwrap();assert!(p[0]>20);assert_eq!(p[3],123);}
    #[test] fn black() {let mut p=[0,0,0,255];enhance_rgba(&mut p,Light::Low).unwrap();assert_eq!(p,[0,0,0,255]);}
    #[test] fn bright() {let mut p=[220,220,220,42];enhance_rgba(&mut p,Light::Low).unwrap();assert_eq!(p,[220,220,220,42]);}
    #[test] fn normal() {let mut p=[20,30,40,50];enhance_rgba(&mut p,Light::Normal).unwrap();assert_eq!(p,[20,30,40,50]);}
    #[test] fn infrared() {let mut p=[20,30,40,50];enhance_rgba(&mut p,Light::Infrared).unwrap();assert_eq!(p,[20,30,40,50]);}
    #[test] fn invalid() {assert!(enhance_rgba(&mut [0,0,0],Light::Low).is_err());}
    #[test] fn empty() {assert!(enhance_rgba(&mut [],Light::Low).is_ok());}
}
