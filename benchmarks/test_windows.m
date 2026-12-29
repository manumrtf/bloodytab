// Opens N test windows, behind everything else and each with a different drawing. They close when it is killed.
#import <Cocoa/Cocoa.h>
@interface TestView : NSView @property int n; @end
@implementation TestView
- (void)drawRect:(NSRect)r {
    [[NSColor colorWithHue:(self.n * 37 % 100) / 100. saturation:.35 brightness:.95 alpha:1] setFill]; NSRectFill(self.bounds);
    NSMutableString *s = [NSMutableString new]; for (int i = 0; i < 60; i++) [s appendFormat:@"%d · line %d of the test window, with text so that the thumbnail has some detail\n", i * self.n, i];
    [s drawInRect:NSInsetRect(self.bounds, 20, 20) withAttributes:@{NSFontAttributeName: [NSFont systemFontOfSize:14]}];
}
@end
int main(int c, char **a) { @autoreleasepool {
    [NSApplication.sharedApplication setActivationPolicy:NSApplicationActivationPolicyRegular]; static NSMutableArray *l; l = [NSMutableArray new];
    for (int i = 0; i < atoi(a[1]); i++) {
        NSWindow *w = [[NSWindow alloc] initWithContentRect:NSMakeRect(60 + i % 10 * 24, 60 + i / 10 * 20, 1100, 700) styleMask:15 backing:NSBackingStoreBuffered defer:NO];
        TestView *v = [TestView new]; v.n = i + 1; w.contentView = v; w.title = [NSString stringWithFormat:@"Test %d", i + 1]; [w orderBack:nil]; [l addObject:w];
    }
    [NSApp run];
} }
