import { test, expect } from "@playwright/test"
import path from "path"

test.describe("PIVT Validation Tool", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/")
    console.log("[Test] Navigated to PIVT homepage")
  })

  test("should display the main page with upload forms", async ({ page }) => {
    // Verify page title and main elements
    await expect(page).toHaveTitle("Pre-Ingest Validation Tool (PIVT)")
    await expect(page.locator("h1")).toHaveText("Pre-Ingest Validation Tool (PIVT)")

    // Verify both upload sections are present
    await expect(page.locator("#placementForm")).toBeVisible()
    await expect(page.locator("#claimForm")).toBeVisible()

    // Verify file inputs and buttons
    await expect(page.locator("#placementFile")).toBeVisible()
    await expect(page.locator("#claimFile")).toBeVisible()
    await expect(page.locator('#placementForm button[type="submit"]')).toHaveText("Validate Placement File")
    await expect(page.locator('#claimForm button[type="submit"]')).toHaveText("Validate Claim File")

    console.log("[Test] Main page elements verified successfully")
  })

  test("should upload a valid Placement file and show success", async ({ page }) => {
    console.log("[Test] Starting valid placement file upload test")

    // Upload valid placement file
    const filePath = path.join(__dirname, "files", "valid_placement.csv")
    await page.locator("#placementFile").setInputFiles(filePath)

    // Verify file name appears in label
    await expect(page.locator('label[for="placementFile"]')).toHaveText("valid_placement.csv")

    // Submit form and wait for validation
    await page.locator('#placementForm button[type="submit"]').click()
    console.log("[Test] Clicked validate placement file button")

    // Wait for loading to appear and disappear
    await expect(page.locator("#loading")).toBeVisible()
    await expect(page.locator("#loading")).toBeHidden()

    // Verify success message appears
    await expect(page.locator("#successMessage")).toBeVisible()
    await expect(page.locator("#successMessage h3")).toHaveText("✓ Validation Successful")

    // Verify no error section is shown
    await expect(page.locator("#errorSection")).toBeHidden()

    console.log("[Test] Valid placement file validation completed successfully")
  })

  test("should upload a Placement file with validation errors", async ({ page }) => {
    console.log("[Test] Starting placement file with errors test")

    // Upload placement file with known errors
    const filePath = path.join(__dirname, "files", "sample_placement_test_cases.csv")
    await page.locator("#placementFile").setInputFiles(filePath)

    // Submit form
    await page.locator('#placementForm button[type="submit"]').click()
    console.log("[Test] Uploaded placement file with validation errors")

    // Wait for validation to complete
    await expect(page.locator("#loading")).toBeVisible()
    await expect(page.locator("#loading")).toBeHidden()

    // Verify error section appears
    await expect(page.locator("#errorSection")).toBeVisible()
    await expect(page.locator("#errorSection h3")).toHaveText("❌ Validation Errors Found")

    // Verify error count is displayed
    const errorCount = await page.locator("#errorCount").textContent()
    expect(Number.parseInt(errorCount)).toBeGreaterThan(0)
    console.log(`[Test] Found ${errorCount} validation errors`)

    // Verify error table is populated
    await expect(page.locator("#errorTable")).toBeVisible()
    await expect(page.locator("#errorTableBody tr")).toHaveCount(Number.parseInt(errorCount))

    // Verify download button appears
    await expect(page.locator("#downloadBtn")).toBeVisible()
    await expect(page.locator("#downloadBtn")).toHaveText("Download Error Report (CSV)")

    // Verify success message is hidden
    await expect(page.locator("#successMessage")).toBeHidden()

    console.log("[Test] Placement file error validation completed successfully")
  })

  test("should upload a valid Claim file and show success", async ({ page }) => {
    console.log("[Test] Starting valid claim file upload test")

    // Upload valid claim file
    const filePath = path.join(__dirname, "files", "valid_claims.txt")
    await page.locator("#claimFile").setInputFiles(filePath)

    // Verify file name appears in label
    await expect(page.locator('label[for="claimFile"]')).toHaveText("valid_claims.txt")

    // Submit form
    await page.locator('#claimForm button[type="submit"]').click()
    console.log("[Test] Clicked validate claim file button")

    // Wait for validation to complete
    await expect(page.locator("#loading")).toBeVisible()
    await expect(page.locator("#loading")).toBeHidden()

    // Verify success message appears
    await expect(page.locator("#successMessage")).toBeVisible()
    await expect(page.locator("#successMessage h3")).toHaveText("✓ Validation Successful")

    // Verify no error section is shown
    await expect(page.locator("#errorSection")).toBeHidden()

    console.log("[Test] Valid claim file validation completed successfully")
  })

  test("should upload a Claim file with validation errors", async ({ page }) => {
    console.log("[Test] Starting claim file with errors test")

    // Upload claim file with known errors
    const filePath = path.join(__dirname, "files", "missing_nm1_il.txt")
    await page.locator("#claimFile").setInputFiles(filePath)

    // Submit form
    await page.locator('#claimForm button[type="submit"]').click()
    console.log("[Test] Uploaded claim file with validation errors")

    // Wait for validation to complete
    await expect(page.locator("#loading")).toBeVisible()
    await expect(page.locator("#loading")).toBeHidden()

    // Verify error section appears
    await expect(page.locator("#errorSection")).toBeVisible()
    await expect(page.locator("#errorSection h3")).toHaveText("❌ Validation Errors Found")

    // Verify error count and table
    const errorCount = await page.locator("#errorCount").textContent()
    expect(Number.parseInt(errorCount)).toBeGreaterThan(0)
    console.log(`[Test] Found ${errorCount} validation errors in claim file`)

    // Verify error table contains specific validation errors
    await expect(page.locator("#errorTable")).toBeVisible()
    await expect(page.locator("#errorTableBody tr")).toHaveCount(Number.parseInt(errorCount))

    // Check for specific error messages related to missing segments
    const errorMessages = await page.locator("#errorTableBody td:nth-child(3)").allTextContents()
    const hasSegmentError = errorMessages.some(
      (msg) => msg.includes("Missing") || msg.includes("segment") || msg.includes("NM1"),
    )
    expect(hasSegmentError).toBeTruthy()

    // Verify download button appears
    await expect(page.locator("#downloadBtn")).toBeVisible()

    console.log("[Test] Claim file error validation completed successfully")
  })

  test("should handle empty file submission gracefully", async ({ page }) => {
    console.log("[Test] Testing empty file submission")

    // Try to submit placement form without selecting a file
    await page.locator('#placementForm button[type="submit"]').click()

    // Verify browser validation prevents submission (file input is required)
    // The form should not submit and no loading/results should appear
    await expect(page.locator("#loading")).toBeHidden()
    await expect(page.locator("#results")).toBeHidden()

    // Try the same with claim form
    await page.locator('#claimForm button[type="submit"]').click()

    // Verify no validation occurs
    await expect(page.locator("#loading")).toBeHidden()
    await expect(page.locator("#results")).toBeHidden()

    console.log("[Test] Empty file submission handled correctly")
  })

  test("should download error report CSV when errors are present", async ({ page }) => {
    console.log("[Test] Testing CSV download functionality")

    // Upload a file with errors first
    const filePath = path.join(__dirname, "files", "sample_placement_test_cases.csv")
    await page.locator("#placementFile").setInputFiles(filePath)
    await page.locator('#placementForm button[type="submit"]').click()

    // Wait for validation to complete
    await expect(page.locator("#loading")).toBeHidden()
    await expect(page.locator("#errorSection")).toBeVisible()

    // Set up download promise before clicking
    const downloadPromise = page.waitForDownload()

    // Click download button
    await page.locator("#downloadBtn").click()
    console.log("[Test] Clicked download error report button")

    // Wait for download to complete
    const download = await downloadPromise

    // Verify download properties
    expect(download.suggestedFilename()).toBe("validation_errors.csv")

    console.log("[Test] CSV download completed successfully")
  })

  test("should update file input labels when files are selected", async ({ page }) => {
    console.log("[Test] Testing file input label updates")

    // Test placement file input
    const placementFilePath = path.join(__dirname, "files", "valid_placement.csv")
    await page.locator("#placementFile").setInputFiles(placementFilePath)

    // Verify label updates to show filename
    await expect(page.locator('label[for="placementFile"]')).toHaveText("valid_placement.csv")
    await expect(page.locator('label[for="placementFile"]')).toHaveClass(/file-selected/)

    // Test claim file input
    const claimFilePath = path.join(__dirname, "files", "valid_claims.txt")
    await page.locator("#claimFile").setInputFiles(claimFilePath)

    // Verify label updates to show filename
    await expect(page.locator('label[for="claimFile"]')).toHaveText("valid_claims.txt")
    await expect(page.locator('label[for="claimFile"]')).toHaveClass(/file-selected/)

    console.log("[Test] File input labels updated correctly")
  })
})
