"""Generate two versions of a synthetic Objective-C excerpt for static review."""
import argparse
import tempfile
from pathlib import Path


CALL = "    [self preparePreviewForAsset:asset];"
WORKER = """    dispatch_async(dispatch_get_global_queue(QOS_CLASS_UTILITY, 0), ^{
        [self preparePreviewForAsset:asset];
    });"""
JOIN = """    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_UTILITY, 0), ^{
        [self preparePreviewForAsset:asset];
        dispatch_semaphore_signal(done);
    });
    dispatch_semaphore_wait(done, DISPATCH_TIME_FOREVER);"""

CELL = """- (NSInteger)collectionView:(UICollectionView *)view numberOfItemsInSection:(NSInteger)section {
    return self.assets.count;
}

- (UICollectionViewCell *)collectionView:(UICollectionView *)view cellForItemAtIndexPath:(NSIndexPath *)path {
    UICollectionViewCell *cell = [view dequeueReusableCellWithReuseIdentifier:@"Tile" forIndexPath:path];
    PHAsset *asset = self.assets[path.item];
    cell.accessibilityLabel = asset.isFavorite ? @"Favorite" : @"Photo";
    [self preparePreviewForAsset:asset];
    return cell;
}"""

UNKNOWN = """- (void)acceptAsset:(PHAsset *)asset {
    [self preparePreviewForAsset:asset];
}"""

REQUEST = """- (void)cachePreviewForAsset:(PHAsset *)asset {
    PHImageRequestOptions *options = [PHImageRequestOptions new];
    options.synchronous = YES;
    options.networkAccessAllowed = YES;
    [[PHImageManager defaultManager] requestImageForAsset:asset
        targetSize:CGSizeMake(96, 96)
        contentMode:PHImageContentModeAspectFill
        options:options
        resultHandler:^(UIImage *image, NSDictionary *info) {
            if (image) [self.cache setObject:image forKey:asset.localIdentifier];
        }];
}"""


def grid(entry=CELL, request=REQUEST):
    protocol = "" if entry == UNKNOWN else " <UICollectionViewDataSource>"
    declaration = "" if request else """
@interface Grid (Images)
- (void)cachePreviewForAsset:(PHAsset *)asset;
@end
"""
    return f"""#import <UIKit/UIKit.h>
#import <Photos/Photos.h>

@interface Grid : NSObject{protocol}
@property (nonatomic, copy) NSArray<PHAsset *> *assets;
@property (nonatomic, strong) NSCache *cache;
@end
{declaration}
@implementation Grid
{entry}

- (void)preparePreviewForAsset:(PHAsset *)asset {{
    [self cachePreviewForAsset:asset];
}}

{request}
@end
"""


ASYNC = REQUEST.replace("synchronous = YES", "synchronous = NO")
OVERWRITE = ASYNC.replace("    options.synchronous = NO;",
                          "    options.synchronous = YES;\n    options.synchronous = NO;")
OTHER = REQUEST.replace("    [[PHImageManager", """    PHImageRequestOptions *delivery = [PHImageRequestOptions new];
    delivery.networkAccessAllowed = options.networkAccessAllowed;
    delivery.synchronous = NO;
    [[PHImageManager""").replace("options:options", "options:delivery")
UNUSED = CELL.replace(CALL + "\n", "")
SELECTOR = "    (void)@selector(requestImageForAsset:targetSize:contentMode:options:resultHandler:);"

CASES = {
    "online": (grid(request=ASYNC), grid()),
    "offline": tuple(grid(request=r.replace("networkAccessAllowed = YES", "networkAccessAllowed = NO"))
                     for r in (ASYNC, REQUEST)),
    "fix": (grid(), grid(request=ASYNC)),
    "background": tuple(grid(CELL.replace(CALL, WORKER), r) for r in (ASYNC, REQUEST)),
    "async": (grid(request=ASYNC.replace("networkAccessAllowed = YES", "networkAccessAllowed = NO")),
              grid(request=ASYNC)),
    "overwrite": (grid(request=ASYNC), grid(request=OVERWRITE)),
    "other_options": (grid(request=ASYNC), grid(request=OTHER)),
    "caller": (grid(UNUSED), grid()),
    "join": (grid(CELL.replace(CALL, WORKER)), grid(CELL.replace(CALL, JOIN))),
    "missing": (grid(UNUSED, ""), grid(CELL, "")),
    "selector": (grid(UNUSED, ""), grid(CELL.replace(CALL, SELECTOR), "")),
    "unknown_executor": (grid(UNKNOWN, ASYNC), grid(UNKNOWN)),
}


def pair(name):
    """Return the before and after contents of Grid.m, without writing files."""
    return CASES[name]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    before, after = pair(parser.parse_args().case)
    root = Path(tempfile.mkdtemp(prefix="review-"))
    for version, source in (("before", before), ("after", after)):
        (root / version).mkdir()
        (root / version / "Grid.m").write_text(source, encoding="utf-8")
    print(root)
