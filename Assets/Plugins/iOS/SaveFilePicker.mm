// iOS's share sheet and file browser for save files, called by SaveFiles.cs. Answers go to GameRunner.OnFilePicker:
// "ok", "cancel" or "error: why". Written to compile with or without ARC.
#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>

extern "C" void UnitySendMessage(const char* object, const char* method, const char* message);
extern UIViewController* UnityGetGLViewController();

static void LemrovAnswer(NSString* message)
{
    UnitySendMessage("Lemrov", "OnFilePicker", [message UTF8String]);
}

@interface LemrovFilePicker : NSObject <UIDocumentPickerDelegate>
@property (nonatomic, copy) NSString* path;
@end

@implementation LemrovFilePicker
- (void)documentPicker:(UIDocumentPickerViewController*)controller didPickDocumentsAtURLs:(NSArray<NSURL*>*)urls
{
    NSURL* url = [urls firstObject];
    if (url == nil) { LemrovAnswer(@"cancel"); return; }
    NSError* error = nil;
    NSData* data = [NSData dataWithContentsOfURL:url options:NSDataReadingMappedIfSafe error:&error];
    if (data == nil) { LemrovAnswer([NSString stringWithFormat:@"error: %@", [error localizedDescription]]); return; }
    if ([data length] > 32 * 1024 * 1024) { LemrovAnswer(@"error: the file is too big to be a save"); return; }
    if (![data writeToFile:self.path options:NSDataWritingAtomic error:&error])
    {
        LemrovAnswer([NSString stringWithFormat:@"error: %@", [error localizedDescription]]);
        return;
    }
    LemrovAnswer(@"ok");
}

- (void)documentPickerWasCancelled:(UIDocumentPickerViewController*)controller
{
    LemrovAnswer(@"cancel");
}
@end

static LemrovFilePicker* lemrovPicker = nil;

extern "C" void LemrovShareFile(const char* path)
{
    NSURL* url = [NSURL fileURLWithPath:[NSString stringWithUTF8String:path]];
    UIActivityViewController* sheet = [[UIActivityViewController alloc] initWithActivityItems:@[ url ] applicationActivities:nil];
    sheet.completionWithItemsHandler = ^(UIActivityType type, BOOL completed, NSArray* items, NSError* error)
    {
        if (error != nil) LemrovAnswer([NSString stringWithFormat:@"error: %@", [error localizedDescription]]);
        else LemrovAnswer(completed ? @"ok" : @"cancel");
    };
    UIViewController* host = UnityGetGLViewController();
    // An iPad shows the sheet as a bubble and needs to know where from: the middle of the screen.
    UIPopoverPresentationController* bubble = sheet.popoverPresentationController;
    if (bubble != nil)
    {
        bubble.sourceView = host.view;
        bubble.sourceRect = CGRectMake(CGRectGetMidX(host.view.bounds), CGRectGetMidY(host.view.bounds), 1, 1);
        bubble.permittedArrowDirections = (UIPopoverArrowDirection)0;
    }
    [host presentViewController:sheet animated:YES completion:nil];
}

extern "C" void LemrovOpenFile(const char* path)
{
    if (lemrovPicker == nil) lemrovPicker = [[LemrovFilePicker alloc] init];
    lemrovPicker.path = [NSString stringWithUTF8String:path];
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
    // The older call: its iOS 14 replacement needs another framework linked, and this one still works.
    UIDocumentPickerViewController* browser = [[UIDocumentPickerViewController alloc] initWithDocumentTypes:@[ @"public.item" ] inMode:UIDocumentPickerModeImport];
#pragma clang diagnostic pop
    browser.delegate = lemrovPicker;
    [UnityGetGLViewController() presentViewController:browser animated:YES completion:nil];
}
