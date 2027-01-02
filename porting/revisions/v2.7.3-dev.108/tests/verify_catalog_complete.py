"""Verify every actual Catalog/Playlist method using common real D8 output."""
from pathlib import Path
import sys
from verify_playlist_complete import verify as verify_prior_and_playlist, nd
from verify_catalog_residual import residual

def verify(generated,accepted):
    g,a=map(Path,(generated,accepted))
    rows=verify_prior_and_playlist(g,a)
    extra=residual(g/'CatalogReorder98.smali',a/'CatalogReorder98.smali')
    assert len(extra)==14 and not set(extra)&set(rows['CatalogReorder98'])
    rows['CatalogReorder98'].update(extra)
    assert {k:len(v) for k,v in rows.items()}=={'CatalogReorder98':46,'PlaylistCatalogD2':28}
    print('PASS complete current Catalog 46 + Playlist 28, all finite/inductive ordered effects',flush=True)
    return rows
if __name__=='__main__':verify(*sys.argv[1:])
