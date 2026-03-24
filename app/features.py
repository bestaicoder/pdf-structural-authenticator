import fitz

def extract_pdf_features(file_path: str) -> dict:
    """
    Extracts deep structural features from a PDF file using PyMuPDF.
    Returns a dictionary of features.
    """
    features = {
        'creator': '',
        'producer': '',
        'format': '',
        'has_mod_date_anomaly': False,
        'page_count': 0,
        'page_1_width': 0.0,
        'page_1_height': 0.0,
        'fonts_count_p1': 0,
        'font_types_p1': [],
        'images_count_p1': 0,
        'img_0_width': 0,
        'img_0_height': 0,
        'img_0_bpc': 0,
        'img_0_colorspace': '',
        'vector_draws_count_p1': 0,
        'has_acroform': False,
        'is_encrypted': False
    }

    try:
        with fitz.open(file_path) as doc:
            features['is_encrypted'] = doc.is_encrypted
            features['page_count'] = doc.page_count
            
            try:
                features['has_acroform'] = getattr(doc, 'is_form_pdf', False)
            except Exception:
                pass
            
            meta = doc.metadata or {}
            features['creator'] = str(meta.get('creator') or '').strip()
            features['producer'] = str(meta.get('producer') or '').strip()
            features['format'] = str(meta.get('format') or '').strip()
            
            c_date = meta.get('creationDate')
            m_date = meta.get('modDate')
            if c_date and m_date and isinstance(c_date, str) and isinstance(m_date, str):
                if c_date != m_date:
                    features['has_mod_date_anomaly'] = True

            if features['page_count'] > 0 and not features['is_encrypted']:
                try:
                    page = doc[0]
                    features['page_1_width'] = round(float(page.rect.width), 1)
                    features['page_1_height'] = round(float(page.rect.height), 1)
                    
                    fonts = page.get_fonts()
                    features['fonts_count_p1'] = len(fonts)
                    features['font_types_p1'] = sorted(list({
                        f[2] for f in fonts if len(f) > 2 and isinstance(f[2], str)
                    }))
                    
                    images = page.get_images()
                    features['images_count_p1'] = len(images)
                    if images:
                        img = images[0]
                        features['img_0_width'] = int(img[2]) if len(img) > 2 else 0
                        features['img_0_height'] = int(img[3]) if len(img) > 3 else 0
                        features['img_0_bpc'] = int(img[4]) if len(img) > 4 else 0
                        features['img_0_colorspace'] = str(img[5]) if len(img) > 5 else ''
                        
                    features['vector_draws_count_p1'] = len(page.get_drawings())
                    
                except Exception:
                    pass
    except Exception:
        pass

    return features
